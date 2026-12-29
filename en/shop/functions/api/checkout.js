// Cloudflare Pages Function：POST /shop/api/checkout
// Unified checkout entrance. Default "no receipt": always 503 when SHOP_SALE_OPEN is not set or not equal to "1".
// After receiving the order: generate redirection according to gateway (Green World = automatically send the form; LINE Pay = return the paymentUrl of the request)
//Environment variables: SHOP_SALE_OPEN / SHOP_GATEWAYS (comma list, example: ecpay, linepay)
//           ECPAY_MERCHANT_ID / ECPAY_HASH_KEY / ECPAY_HASH_IV / ECPAY_ENV(stage|production)
//           LINEPAY_CHANNEL_ID / LINEPAY_CHANNEL_SECRET / LINEPAY_ENV(sandbox|production)
// ORDERS (KV, selected; it can run without binding, but the order cannot be found when the page is reopened)

import {
  isSaleOpen, availableMethods, GATEWAYS, ecpayCheckMac, linepayRequest, missingKeys,
} from '../_lib/gateways.js';

const json = (body, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
});

const str = (v, max = 120) => (typeof v === 'string' ? v.slice(0, max) : '');
const num = (v) => (typeof v === 'number' && Number.isFinite(v) ? Math.max(0, Math.round(v)) : 0);

function itemSummary(items) {
  return (items || []).map((it) => `${str(it.name, 40)}×${num(it.qty)}`).join('、').slice(0, 200);
}

export async function onRequestPost({ request, env }) {
  // ① Master switch for acquiring orders: closed by default
  if (!isSaleOpen(env)) {
    return json({
      ok: false, saleOpen: false, code: 'SHOP_CLOSED',
      error: 'The store is not open for receipt (SHOP_SALE_OPEN is not open)',
    }, 503);
  }

  let payload;
  try { payload = await request.json(); } catch { return json({ ok: false, error: 'invalid json' }, 400); }

  const order = payload && payload.order;
  if (!order || !order.orderNo) return json({ ok: false, error: 'missing order' }, 400);

  const gatewayId = str(payload.gateway, 20) || 'ecpay';
  const sub = str(payload.sub, 20) || 'credit';
  const enabled = String(env.SHOP_GATEWAYS || 'ecpay').split(',').map((s) => s.trim()).filter(Boolean);

  const allowed = availableMethods(env, enabled);
  if (!allowed.some((m) => m.gateway === gatewayId && m.sub === sub)) {
    const gw = GATEWAYS.find((g) => g.id === gatewayId);
    const miss = gw ? missingKeys(env, gatewayId) : [];
    return json({
      ok: false, code: 'GATEWAY_UNAVAILABLE',
      error: miss.length
        ? `${gatewayId} missing environment variable: ${miss.join(', ')}`
        : `${gatewayId}/${sub} is not currently enabled`,
    }, 400);
  }

  const total = num(order.totals && order.totals.total);
  if (total <= 0) return json({ ok: false, error: 'The amount is incorrect' }, 400);

  const receiver = order.receiver || {};
  if (!str(receiver.name, 40) || !/^09\d{8}$/.test(str(receiver.phone, 12))) {
    return json({ ok: false, error: 'The format of the recipient’s name or mobile phone is wrong' }, 400);
  }

  const orderNo = str(order.orderNo, 20).toUpperCase();
  const siteOrigin = new URL(request.url).origin;
  const stored = {
    orderNo, gateway: gatewayId, sub, status: 'pending',
    amount: total, items: (order.items || []).slice(0, 60).map((it) => ({
      sku: str(it.sku, 40), name: str(it.name, 100), qty: num(it.qty), price: num(it.price),
    })),
    receiver: { name: str(receiver.name, 40), phone: str(receiver.phone, 12), email: str(receiver.email, 120) },
    shipMethodName: str(order.shipMethodName, 40),
    storeId: str(order.storeId, 20),
    storeName: str(order.storeName, 60),
    addressText: str(order.addressText, 160),
    createdAt: new Date().toISOString(),
  };

  // Deposit receipt (deposit only if KV is tied; the same number will not be covered)
  if (env.ORDERS) {
    const key = 'order:' + orderNo;
    if (!(await env.ORDERS.get(key))) {
      await env.ORDERS.put(key, JSON.stringify(stored), { expirationTtl: 60 * 60 * 24 * 180 });
    }
  }

  const itemName = itemSummary(stored.items) || 'Order item';

  // ② Green World: Group the AioCheckOut form and return { fields, action } to let the front end automatically send it out
  if (gatewayId === 'ecpay') {
    const env2 = String(env.ECPAY_ENV || 'stage') === 'production' ? 'production' : 'stage';
    const action = env2 === 'production'
      ? 'https://payment.ecpay.com.tw/Cashier/AioCheckOut/V5'
      : 'https://payment-stage.ecpay.com.tw/Cashier/AioCheckOut/V5';
    const ts = Math.floor(Date.now() / 1000);
    const fields = {
      MerchantID: env.ECPAY_MERCHANT_ID,
      MerchantTradeNo: orderNo.replace(/[^A-Za-z0-9]/g, '').slice(0, 20),
      MerchantTradeDate: new Date(ts * 1000).toLocaleString('sv-SE', { timeZone: 'Asia/Taipei' }).replace('T', ' ').slice(0, 19),
      PaymentType: 'aio',
      TotalAmount: String(total),
      TradeDesc: 'Online order',
      ItemName: itemName,
      ReturnURL: `${siteOrigin}/shop/api/notify/ecpay`,
      OrderResultURL: `${siteOrigin}/shop/?paid=1&no=${orderNo}`,
      ChoosePayment: sub === 'atm' ? 'ATM' : sub === 'cvs' ? 'CVS' : 'Credit',
      EncryptType: '1',
      CustomField1: sub,
    };
    fields.CheckMacValue = await ecpayCheckMac(fields, env.ECPAY_HASH_KEY, env.ECPAY_HASH_IV);
    return json({ ok: true, gateway: 'ecpay', action, fields, orderNo });
  }

  // ③ LINE Pay: return paymentUrl, front-end redirection
  if (gatewayId === 'linepay') {
    try {
      const info = await linepayRequest(env, {
        amount: total,
        orderNo,
        productName: itemName,
        returnUrl: `${siteOrigin}/shop/?linepay=cancel&no=${orderNo}`,
        confirmUrl: `${siteOrigin}/shop/api/linepay/confirm?no=${orderNo}`,
      });
      return json({ ok: true, gateway: 'linepay', paymentUrl: info.paymentUrl, transactionId: info.transactionId, orderNo });
    } catch (e) {
      return json({ ok: false, code: 'GATEWAY_ERROR', error: String(e.message || e).slice(0, 200) }, 502);
    }
  }

  return json({ ok: false, code: 'NOT_IMPLEMENTED', error: `${gatewayId} has not been implemented yet` }, 501);
}

export async function onRequestGet() {
  return json({ ok: false, error: 'method not allowed' }, 405);
}
