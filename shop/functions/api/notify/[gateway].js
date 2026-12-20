// Cloudflare Pages Function：POST /shop/api/notify/ecpay
// 綠界 Server 端回呼：驗 CheckMacValue → 改訂單狀態 → 寄信（可選）
// 回傳必須是純文字 "1|OK"，否則綠界會重送。
import { ecpayVerify, isSaleOpen } from '../../_lib/gateways.js';

export async function onRequestPost({ request, env }) {
  const ctype = request.headers.get('content-type') || '';
  let payload = {};
  if (ctype.includes('application/json')) payload = await request.json().catch(() => ({}));
  else {
    const text = await request.text().catch(() => '');
    payload = Object.fromEntries(new URLSearchParams(text));
  }

  // 未開收單時，任何回呼都不處理（避免舊測試單亂入）
  if (!isSaleOpen(env)) return new Response('0|Shop Closed', { status: 400 });

  const ok = await ecpayVerify(payload, env);
  if (!ok) return new Response('0|CheckMacValue Error', { status: 400 });

  const orderNo = String(payload.MerchantTradeNo || '').toUpperCase();
  const tradeNo = String(payload.TradeNo || '');
  const rtnCode = String(payload.RtnCode || '');
  const amount = Number(payload.TradeAmt || 0);

  if (!env.ORDERS) return new Response('1|OK', { status: 200 });

  const key = 'order:' + orderNo;
  const raw = await env.ORDERS.get(key);
  if (!raw) return new Response('1|OK', { status: 200 });

  let order = {};
  try { order = JSON.parse(raw); } catch { order = {}; }

  // 冪等：同一交易號已入帳就不再改
  if (order.paidTradeNo && order.paidTradeNo === tradeNo) return new Response('1|OK', { status: 200 });

  order.paidTradeNo = tradeNo;
  order.paidAt = new Date().toISOString();
  order.status = rtnCode === '1' ? 'paid' : 'failed';
  order.paidAmount = amount;
  order.paymentType = String(payload.PaymentType || '');
  await env.ORDERS.put(key, JSON.stringify(order), { expirationTtl: 60 * 60 * 24 * 180 });

  // 寄信（有設才寄）
  if (env.ORDER_TO && env.RESEND_API_KEY && rtnCode === '1') {
    try {
      await fetch('https://api.resend.com/emails', {
        method: 'POST',
        headers: { authorization: `Bearer ${env.RESEND_API_KEY}`, 'content-type': 'application/json' },
        body: JSON.stringify({
          from: env.ORDER_FROM || 'ShopKit <onboarding@resend.dev>',
          to: [env.ORDER_TO],
          subject: `已付款 ${orderNo}`,
          text: `訂單 ${orderNo} 已付款，金額 ${amount}，交易號 ${tradeNo}`,
        }),
      });
    } catch { /* 寄信失敗不影響回呼結果 */ }
  }

  return new Response('1|OK', { status: 200 });
}
