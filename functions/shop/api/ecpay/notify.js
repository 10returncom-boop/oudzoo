// POST /shop/api/ecpay/notify
// 綠界的伺服器端回呼（ReturnURL 與 PaymentInfoURL 共用這支）
//   - 付款完成通知：RtnCode=1 + PaymentDate → 標記 D1 訂單已付款
//   - ATM／超商取號通知：有 vAccount／PaymentNo → 記下繳費資訊，狀態改待繳費
//   - 失敗通知：RtnCode≠1 → 標記 failed
//
// 回應主體必須是「1|OK」，否則綠界會持續重送。簽章驗不過一律不動作。

import { verifyCheckMacValue } from '../_lib/ecpay.js';
import { text } from '../_lib/store.js';
import { getOrder, markPaid, setPendingPaymentInfo, setStatus, logEvent } from '../_lib/store.js';

function orderNoFrom(params) {
  const custom = String(params.CustomField1 || '').trim().toUpperCase();
  if (/^SK\d{6}[A-Z0-9]{4}$/.test(custom)) return custom;
  // 退回用 MerchantTradeNo 推（本站格式：訂單編號 + T + 4 碼）
  const m = /^(SK\d{6}[A-Z0-9]{4})T[A-Z0-9]{4}$/.exec(String(params.MerchantTradeNo || '').toUpperCase());
  return m ? m[1] : '';
}

async function readParams(request) {
  const ct = (request.headers.get('content-type') || '').toLowerCase();
  if (ct.includes('application/json')) {
    const j = await request.json();
    return Object.fromEntries(Object.entries(j || {}).map(([k, v]) => [k, String(v)]));
  }
  const form = await request.formData();
  return Object.fromEntries([...form.entries()].map(([k, v]) => [k, String(v)]));
}

export async function onRequestPost({ request, env }) {
  let params;
  try {
    params = await readParams(request);
  } catch (e) {
    return text('0|Bad Request', 400);
  }

  const orderNo = orderNoFrom(params);

  if (!env.ECPAY_HASH_KEY || !env.ECPAY_HASH_IV) {
    await logEvent(env, { orderNo, source: 'notify', rtnMsg: 'hash key missing', raw: params });
    return text('0|Config Error', 500);
  }

  const valid = await verifyCheckMacValue(params, env.ECPAY_HASH_KEY, env.ECPAY_HASH_IV);
  if (!valid) {
    await logEvent(env, { orderNo, source: 'notify', rtnMsg: 'CheckMacValue 驗證失敗（可能是偽造或金鑰不符）', raw: params });
    return text('0|CheckMacValue Error', 400);
  }

  if (!orderNo) {
    await logEvent(env, { source: 'notify', rtnMsg: '找不到對應訂單編號', raw: params });
    return text('1|OK'); // 回應 OK 避免無限重送，但已留紀錄等人處理
  }

  let row = null;
  try {
    row = await getOrder(env, orderNo);
  } catch (e) {
    await logEvent(env, { orderNo, source: 'notify', rtnMsg: 'D1 讀取失敗：' + e.message, raw: params });
    return text('0|DB Error', 500);
  }
  if (!row) {
    await logEvent(env, { orderNo, source: 'notify', rtnMsg: 'D1 查無此訂單', raw: params });
    return text('1|OK');
  }

  const rtnCode = String(params.RtnCode || '');
  const rtnMsg = String(params.RtnMsg || '');
  const tradeAmt = Number(params.TradeAmt || 0) || 0;
  const hasPayDate = !!params.PaymentDate;
  const pickupInfo = !!(params.PaymentNo || params.vAccount);

  await logEvent(env, {
    orderNo, source: hasPayDate ? 'notify-paid' : (pickupInfo ? 'notify-pickup' : 'notify'),
    rtnCode, rtnMsg, amount: tradeAmt, tradeNo: params.TradeNo || '', raw: params,
  });

  // 已是付款完成之後的狀態（已付款／已出貨／已送達／已退款）就不再改（綠界會重送多次）
  if (['paid', 'shipped', 'delivered', 'refunded'].includes(row.status)) return text('1|OK');

  if (rtnCode === '1' && hasPayDate) {
    if (tradeAmt !== Number(row.amount)) {
      await setStatus(env, orderNo, 'failed', rtnCode, '金額不符：回傳 ' + tradeAmt + '，訂單 ' + row.amount);
      return text('1|OK');
    }
    await markPaid(env, orderNo, {
      paidAt: params.PaymentDate || '',
      tradeNo: params.TradeNo || '',
      paymentType: params.PaymentType || '',
      rtnCode, rtnMsg, amount: tradeAmt,
    });
    return text('1|OK');
  }

  if (rtnCode === '1' && pickupInfo) {
    const isAtm = !!params.vAccount;
    await setPendingPaymentInfo(env, orderNo, {
      status: isAtm ? 'await_atm' : 'await_cvs',
      vaAccount: params.vAccount || '',
      paymentNo: params.PaymentNo || '',
      expireDate: params.ExpireDate || '',
      rtnCode, rtnMsg,
    });
    return text('1|OK');
  }

  if (rtnCode !== '1') {
    await setStatus(env, orderNo, 'failed', rtnCode, rtnMsg);
    return text('1|OK');
  }

  return text('1|OK');
}

export async function onRequestGet() {
  return text('ECPay notify endpoint (POST only)', 405);
}
