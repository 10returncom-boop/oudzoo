// Cloudflare Pages Function：POST /shop/api/notify/ecpay
// Green World Server callback: Check CheckMacValue → Change order status → Send letter (optional)
// The response must be plain text "1|OK", otherwise the green field will resend.
import { ecpayVerify, isSaleOpen } from '../../_lib/gateways.js';

export async function onRequestPost({ request, env }) {
  const ctype = request.headers.get('content-type') || '';
  let payload = {};
  if (ctype.includes('application/json')) payload = await request.json().catch(() => ({}));
  else {
    const text = await request.text().catch(() => '');
    payload = Object.fromEntries(new URLSearchParams(text));
  }

  // When the order is not issued, any callback will not be processed (to avoid the intrusion of old test orders)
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

  // Idempotent: the same transaction number will not be changed once it has been entered into the account.
  if (order.paidTradeNo && order.paidTradeNo === tradeNo) return new Response('1|OK', { status: 200 });

  order.paidTradeNo = tradeNo;
  order.paidAt = new Date().toISOString();
  order.status = rtnCode === '1' ? 'paid' : 'failed';
  order.paidAmount = amount;
  order.paymentType = String(payload.PaymentType || '');
  await env.ORDERS.put(key, JSON.stringify(order), { expirationTtl: 60 * 60 * 24 * 180 });

  //Send a letter (only send if you have the settings)
  if (env.ORDER_TO && env.RESEND_API_KEY && rtnCode === '1') {
    try {
      await fetch('https://api.resend.com/emails', {
        method: 'POST',
        headers: { authorization: `Bearer ${env.RESEND_API_KEY}`, 'content-type': 'application/json' },
        body: JSON.stringify({
          from: env.ORDER_FROM || 'ShopKit <onboarding@resend.dev>',
          to: [env.ORDER_TO],
          subject: `paid ${orderNo}`,
          text: `Order ${orderNo} has been paid, amount ${amount}, transaction number ${tradeNo}`,
        }),
      });
    } catch { /* Failure to send the letter does not affect the callback result */ }
  }

  return new Response('1|OK', { status: 200 });
}
