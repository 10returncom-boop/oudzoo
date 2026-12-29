// Cloudflare Pages Function：GET /shop/api/linepay/confirm?no=XXX&transactionId=YYY
// Confirmation step after LINE Pay is imported; the order will be changed to paid only after success.
import { linepayConfirm, isSaleOpen } from '../../_lib/gateways.js';

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const orderNo = (url.searchParams.get('no') || '').toUpperCase();
  const transactionId = url.searchParams.get('transactionId') || '';
  const back = `/shop/?no=${encodeURIComponent(orderNo)}`;

  if (!isSaleOpen(env)) return Response.redirect(`${url.origin}/shop/?linepay=closed&no=${encodeURIComponent(orderNo)}`, 302);
  if (!orderNo || !transactionId) return Response.redirect(`${url.origin}${back}&linepay=bad`, 302);

  const key = 'order:' + orderNo;
  let order = null;
  if (env.ORDERS) {
    const raw = await env.ORDERS.get(key);
    if (raw) { try { order = JSON.parse(raw); } catch { order = null; } }
  }
  const amount = order ? Number(order.amount || 0) : 0;
  if (!order || !amount) return Response.redirect(`${url.origin}${back}&linepay=notfound`, 302);

  try {
    const info = await linepayConfirm(env, { transactionId, amount });
    order.status = 'paid';
    order.paidAt = new Date().toISOString();
    order.paidTradeNo = String(transactionId);
    order.paymentType = 'linepay';
    if (env.ORDERS) await env.ORDERS.put(key, JSON.stringify(order), { expirationTtl: 60 * 60 * 24 * 180 });
    return Response.redirect(`${url.origin}${back}&linepay=ok`, 302);
  } catch (e) {
    return Response.redirect(`${url.origin}${back}&linepay=fail`, 302);
  }
}
