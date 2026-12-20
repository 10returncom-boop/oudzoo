// POST /shop/api/checkout
// 331 / ShopKit 結帳入口：驗資料 → 伺服器端重算金額 → 寫 D1 → 回傳綠界 AioCheckOut 參數
//
// 防護層（依 15 項金流清單）：
//   1. 全域販售開關 is_sale_open（D1 settings），關閉時任何請求都不能建綠界單
//   2. 速率限制（每 IP 每小時 12 次，另有 60 秒同購物車防重複）
//   3. Cloudflare Turnstile（有設 TURNSTILE_SECRET 才啟用）
//   4. 金額一律由 pricing.js 重算，不信任前端
//   5. 參數型別／長度／格式檢查後才進 SQL（全部走 prepared statement）
//
// 詢價單（整車單價 0）只建單、不進金流。

import { RULES } from './_lib/pricing.js';
import { priceItems, computeTotals, PriceError } from './_lib/totals.js';
import { json, db, getOrder, insertOrder, setPaymentMethod, logEvent } from './_lib/store.js';
import {
  buildCheckoutParams, buildItemName, ecpayAction, baseUrl, makeCheckMacValue,
} from './_lib/ecpay.js';
import {
  isSaleOpen, rateLimit, pruneRateLimits, verifyTurnstile, cartHash,
  findRecentDuplicate, clientIp, str, getSetting,
} from './_lib/guard.js';
import {
  GATEWAYS, isSubAllowed, gatewayStates, estimateFee, expireAtFor, needsExpiry, isCross
} from './_lib/gateways.js';

const ORDER_NO_RE = /^SK\d{6}[A-Z0-9]{4}$/;
const pickPayment = (id) => RULES.payment.methods.find((m) => m.id === id) || null;

function fail(error, status = 400, extra) {
  return json({ ok: false, error, ...(extra || {}) }, status);
}

function newTradeNo(orderNo) {
  const chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  let s = '';
  for (let i = 0; i < 4; i++) s += chars[Math.floor(Math.random() * chars.length)];
  return (orderNo + 'T' + s).slice(0, 20);
}

export async function onRequestPost({ request, env }) {
  if (!db(env)) {
    return fail('D1（SHOP_DB）尚未綁定，無法建立訂單。請在 Pages 專案 Settings → Bindings 綁定 D1。', 501);
  }
  if (!env.ECPAY_MERCHANT_ID || !env.ECPAY_HASH_KEY || !env.ECPAY_HASH_IV) {
    return fail('綠界金鑰未設定（ECPAY_MERCHANT_ID / ECPAY_HASH_KEY / ECPAY_HASH_IV）', 501);
  }

  // 全域販售開關：關閉時直接擋掉，不建立任何綠界訂單
  if (!(await isSaleOpen(env))) {
    try { await logEvent(env, { source: 'checkout-blocked', rtnMsg: 'is_sale_open=0' }); } catch (e) {}
    return fail('目前暫停販售，請稍後再試', 503);
  }

  // 速率限制：先擋再說，避免垃圾訂單寫進 D1
  const ip = clientIp(request);
  const rl = await rateLimit(env, 'checkout', ip, 12, 3600);
  if (!rl.ok) {
    return fail('請求過於頻繁，請稍後再試', 429, { retryAfter: Math.ceil(rl.retryAfter) });
  }
  pruneRateLimits(env);

  let body;
  try {
    body = await request.json();
  } catch (e) {
    return fail('invalid json');
  }

  // Turnstile（有設定 secret 才生效）
  const ts = await verifyTurnstile(env, body && body.turnstileToken, ip);
  if (!ts.ok) {
    await logEvent(env, { source: 'turnstile-rejected', rtnMsg: String(ts.reason || ts.codes || '') });
    return fail('人機驗證未通過，請重新整理頁面後再試', 403);
  }

  const orderNo = String((body && body.orderNo) || '').toUpperCase();
  if (!ORDER_NO_RE.test(orderNo)) return fail('訂單編號格式不正確（應為 SK + 6 碼日期 + 4 碼）');

  const payId = str(body.paymentMethod, 20) || 'credit';
  const pay = pickPayment(payId);
  if (!pay) return fail('不支援的付款方式：' + payId);

  /* ---------- 多金流：金流商開關、地區與子付款方式驗證（第 32～36、41 項） ---------- */
  const country = String(request.headers.get('cf-ipcountry') || 'TW').toUpperCase();
  const gwId = str(body.gateway, 20) || 'ecpay';
  const gws = await gatewayStates(env);
  const gw = gws[gwId];
  if (!gw) return fail('不支援的金流商：' + gwId);
  if (!gw.open) return fail('此付款方式目前未開放：' + gw.name, 400);
  if (isCross(gwId) && country === 'TW') return fail('跨境金流僅限海外訂單使用', 400);
  if (gw.kind === 'domestic' && country !== 'TW' && country !== '') {
    return fail('國內金流僅限台灣地區訂單，請改用跨境付款方式', 400);
  }
  if (!isSubAllowed(gwId, payId)) return fail('此金流不支援該付款方式：' + gw.name + ' / ' + payId);
  if (!gw.implemented) {
    return fail(gw.name + ' 尚未開通（缺少商戶金鑰與 API 實作），目前請改用綠界', 501);
  }

  /* ---------- 重新付款：直接沿用 D1 已存的訂單內容與金額 ---------- */
  if (body.repay) {
    const row = await getOrder(env, orderNo);
    if (!row) return fail('找不到這筆訂單', 404);
    if (row.status === 'paid' || row.status === 'shipped' || row.status === 'delivered') {
      return json({ ok: true, alreadyPaid: true, orderNo, amount: row.amount });
    }
    if (row.status === 'cancelled' || row.status === 'refunded') {
      return fail('此訂單已' + (row.status === 'cancelled' ? '取消' : '退款') + '，無法重新付款', 409);
    }
    if (!row.amount || Number(row.amount) <= 0) {
      return json({ ok: true, inquiry: true, orderNo, amount: 0 });
    }
    await setPaymentMethod(env, orderNo, pay.id);
    return await respondWithEcpay(env, request, {
      orderNo,
      amount: Number(row.amount),
      items: JSON.parse(row.items_json || '[]'),
      desc: RULES.shopName + ' 訂單 ' + orderNo,
      pay,
    });
  }

  /* ---------- 新單 ---------- */
  const receiver = body.receiver || {};
  const name = str(receiver.name, 40);
  const phone = str(receiver.phone, 20).replace(/[^0-9]/g, '');
  const email = str(receiver.email, 120);
  if (name.length < 2) return fail('收件人姓名至少 2 個字');
  if (!/^09\d{8}$/.test(phone)) return fail('手機格式應為 09xxxxxxxx');
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return fail('Email 格式不正確');

  const ship = body.ship || {};
  const shipMethod = str(ship.method, 20);
  const storeId = str(ship.storeId, 20);
  const storeName = str(ship.storeName, 40);
  if (shipMethod === 'cvs_pickup' && (!storeId || !storeName)) {
    return fail('超商取貨需填寫門市名稱與門市代號');
  }
  if (shipMethod === 'home_delivery' && !str(ship.addressText, 160) && !str(ship.address, 160)) {
    return fail('宅配需填寫完整收件地址');
  }

  let lines;
  try {
    lines = priceItems(body.items);
  } catch (e) {
    if (e instanceof PriceError) return fail(e.message);
    throw e;
  }

  let totals;
  try {
    totals = computeTotals(lines, body.coupon, shipMethod, str(ship.county, 30), str(ship.district, 30));
  } catch (e) {
    if (e instanceof PriceError) return fail(e.message);
    throw e;
  }

  // 同一訂單編號重送（使用者重整／連點）：已有資料就沿用，不覆蓋金額
  const exist = await getOrder(env, orderNo);
  if (exist) {
    if (Number(exist.amount) === Number(totals.total)) {
      await setPaymentMethod(env, orderNo, pay.id);
      if (!totals.total) return json({ ok: true, inquiry: !!totals.inquiry, orderNo, amount: 0 });
      return await respondWithEcpay(env, request, {
        orderNo, amount: Number(exist.amount),
        items: JSON.parse(exist.items_json || '[]'),
        desc: RULES.shopName + ' 訂單 ' + orderNo,
        pay,
      });
    }
    return fail('同一訂單編號已存在且金額不同，請重新整理頁面後再送出');
  }

  // 防重複下單：同一購物車內容 60 秒內只建一張單
  const idemKey = await cartHash(body.items, body.coupon, shipMethod, str(ship.county, 30));
  const dup = await findRecentDuplicate(env, idemKey, 60);
  if (dup) {
    const row = await getOrder(env, dup.order_no);
    if (row && Number(row.amount) === Number(totals.total)) {
      await setPaymentMethod(env, dup.order_no, pay.id);
      return await respondWithEcpay(env, request, {
        orderNo: dup.order_no,
        amount: Number(row.amount),
        items: JSON.parse(row.items_json || '[]'),
        desc: RULES.shopName + ' 訂單 ' + dup.order_no,
        pay,
      });
    }
  }

  const digital = !!totals.digital;
  const addressText = digital
    ? '線上開通（不寄送）'
    : str(ship.addressText, 160) ||
      (shipMethod === 'cvs_pickup'
        ? str(((ship.cvsBrand || '7-ELEVEN') + ' ' + (ship.county || '') + (ship.district || '') + '｜' + storeName + '（' + storeId + '）'), 160)
        : str((ship.zip || '') + ' ' + (ship.county || '') + (ship.district || '') + ' ' + (ship.address || ''), 160));

  await insertOrder(env, {
    orderNo,
    status: totals.inquiry ? 'inquiry' : 'pending',
    inquiry: !!totals.inquiry,
    amount: totals.total,
    subtotal: totals.subtotal,
    discount: totals.discount,
    shipping: totals.shipping,
    tax: totals.tax,
    coupon: totals.couponApplied || str(body.coupon, 30),
    items: lines,
    receiver: { name, phone, email, line: str(receiver.line, 60) },
    shipMethod: totals.digital ? 'digital' : totals.shipMethod,
    shipMethodName: digital ? '線上開通（不寄送）' : str(ship.shipMethodName, 40) || totals.shipMethodName,
    addressText,
    storeId,
    invoiceText: str(body.invoiceText, 120),
    note: str(body.note, 500),
    paymentMethod: pay.id,
    gateway: gwId,
    subPayment: pay.id,
    expireAt: needsExpiry(pay.id) ? expireAtFor(pay.id) : '',
    feeRate: estimateFee(gwId, pay.id, totals.total).rate,
    feeAmount: estimateFee(gwId, pay.id, totals.total).amount,
    idemKey,
    clientIp: ip,
  });

  await logEvent(env, {
    orderNo, source: 'create', rtnCode: '', rtnMsg: 'order created',
    amount: totals.total, tradeNo: '',
    raw: { payId, totals, items: lines.map((l) => ({ sku: l.sku, qty: l.qty, price: l.price })) },
  });

  // 詢價單：不進金流
  if (totals.inquiry || totals.total <= 0) {
    return json({ ok: true, inquiry: true, orderNo, amount: 0 });
  }

  return await respondWithEcpay(env, request, {
    orderNo,
    amount: totals.total,
    items: lines,
    desc: RULES.shopName + ' 訂單 ' + orderNo,
    pay,
  });
}

async function respondWithEcpay(env, request, o) {
  const base = baseUrl(env, request);
  const tradeNo = newTradeNo(o.orderNo);
  // 商店名稱：D1 settings.shop_name 優先（後台可改，不必重新產生 pricing.js）
  const shopName = (await getSetting(env, 'shop_name', '')) || RULES.shopName;

  const params = buildCheckoutParams({
    merchantId: env.ECPAY_MERCHANT_ID,
    merchantTradeNo: tradeNo,
    totalAmount: o.amount,
    itemName: buildItemName(o.items),
    tradeDesc: (shopName + ' 訂單 ' + o.orderNo).slice(0, 200),
    returnUrl: base + '/shop/api/ecpay/notify',
    paymentInfoUrl: base + '/shop/api/ecpay/notify',
    clientBackUrl: base + '/shop/?pay=' + encodeURIComponent(o.orderNo),
    choosePayment: o.pay.ecpayCode,
    customField1: o.orderNo,
    remark: '訂單 ' + o.orderNo,
  });

  params.CheckMacValue = await makeCheckMacValue(params, env.ECPAY_HASH_KEY, env.ECPAY_HASH_IV);

  return json({
    ok: true,
    orderNo: o.orderNo,
    amount: o.amount,
    merchantTradeNo: tradeNo,
    action: ecpayAction(env),
    env: String(env.ECPAY_ENV || 'test'),
    params,
  });
}

export async function onRequestGet() {
  return fail('method not allowed', 405);
}
