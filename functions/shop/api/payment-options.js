// GET /shop/api/payment-options
// 由後端輸出「這個地區可以用哪些付款方式」（第 34 項）
// 前端不得硬寫付款選項，一律呼叫這支；台灣預設綠界、看不到 PayPal／Stripe。

import { json } from './_lib/store.js';
import { listPaymentOptions } from './_lib/gateways.js';
import { rateLimit, clientIp } from './_lib/guard.js';

export async function onRequestGet({ request, env }) {
  const rl = await rateLimit(env, 'payopt', clientIp(request), 240, 3600);
  if (!rl.ok) return json({ ok: false, error: 'too many requests' }, 429);

  const country = String(request.headers.get('cf-ipcountry') || 'TW').toUpperCase();
  const data = await listPaymentOptions(env, country);
  return json({ ok: true, ...data });
}

export async function onRequest() {
  return json({ ok: false, error: 'method not allowed' }, 405);
}
