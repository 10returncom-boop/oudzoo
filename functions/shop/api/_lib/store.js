// D1（binding：SHOP_DB）存取層
// 方案 A 多租戶：站群共用一顆 D1，所有讀寫都帶 site_id（見 _lib/site.js）

import { siteId } from './site.js';

export const json = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: {
      'content-type': 'application/json; charset=utf-8',
      'cache-control': 'no-store',
    },
  });

export const text = (body, status = 200) =>
  new Response(body, {
    status,
    headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store' },
  });

export const nowIso = () => new Date().toISOString();

export function db(env) {
  return (env && env.SHOP_DB) || null;
}

export function maskPhone(phone) {
  const p = String(phone || '');
  return /^\d{10}$/.test(p) ? p.slice(0, 4) + '***' + p.slice(-3) : '***';
}

export async function getOrder(env, orderNo) {
  const d = db(env);
  if (!d) throw new Error('SHOP_DB 未綁定');
  return await d
    .prepare('SELECT * FROM orders WHERE order_no = ? AND site_id = ?')
    .bind(String(orderNo).toUpperCase(), siteId(env))
    .first();
}

export async function insertOrder(env, o) {
  const d = db(env);
  if (!d) throw new Error('SHOP_DB 未綁定');
  const now = nowIso();
  await d
    .prepare(
      `INSERT INTO orders (
        order_no, created_at, updated_at, status, inquiry, amount, subtotal, discount, shipping, tax,
        coupon, items_json, receiver_json, ship_method, ship_method_name, address_text, invoice_text,
        note, payment_method, store_id, idem_key, client_ip,
        gateway, sub_payment, expire_at, fee_rate, fee_amount, site_id
      ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)`
    )
    .bind(
      o.orderNo, now, now, o.status || 'pending', o.inquiry ? 1 : 0,
      o.amount, o.subtotal, o.discount, o.shipping, o.tax,
      o.coupon || '', JSON.stringify(o.items), JSON.stringify(o.receiver),
      o.shipMethod || '', o.shipMethodName || '', o.addressText || '', o.invoiceText || '',
      o.note || '', o.paymentMethod || '', o.storeId || '', o.idemKey || '', o.clientIp || '',
      o.gateway || 'ecpay', o.subPayment || o.paymentMethod || '', o.expireAt || '',
      Number(o.feeRate) || 0, Number(o.feeAmount) || 0, siteId(env)
    )
    .run();
  return await getOrder(env, o.orderNo);
}

/** 記錄金流商端的交易號（與綠界專用欄位並存，讓多金流共用同一套查詢） */
export async function setProviderTradeNo(env, orderNo, gateway, tradeNo, extra) {
  const d = db(env);
  if (!d) throw new Error('SHOP_DB 未綁定');
  await d
    .prepare(
      `UPDATE orders SET gateway = ?, provider_trade_no = ?, updated_at = ?,
        fee_rate = COALESCE(?, fee_rate), fee_amount = COALESCE(?, fee_amount),
        settle_date = COALESCE(?, settle_date), dispute_no = COALESCE(?, dispute_no)
       WHERE order_no = ? AND site_id = ?`
    )
    .bind(
      String(gateway || 'ecpay'), String(tradeNo || ''), nowIso(),
      extra && extra.feeRate != null ? Number(extra.feeRate) : null,
      extra && extra.feeAmount != null ? Number(extra.feeAmount) : null,
      (extra && extra.settleDate) || null,
      (extra && extra.disputeNo) || null,
      String(orderNo).toUpperCase(), siteId(env)
    )
    .run();
}

export async function setPaymentMethod(env, orderNo, method) {
  const d = db(env);
  if (!d) throw new Error('SHOP_DB 未綁定');
  await d
    .prepare('UPDATE orders SET payment_method = ?, updated_at = ? WHERE order_no = ? AND site_id = ?')
    .bind(String(method || ''), nowIso(), String(orderNo).toUpperCase(), siteId(env))
    .run();
}

export async function markPaid(env, orderNo, info) {
  const d = db(env);
  if (!d) throw new Error('SHOP_DB 未綁定');
  await d
    .prepare(
      `UPDATE orders SET
        status = 'paid', paid_at = COALESCE(paid_at, ?), updated_at = ?,
        ecpay_trade_no = ?, ecpay_payment_type = ?, ecpay_rtn_code = ?,
        ecpay_rtn_msg = ?, ecpay_amount = ?
      WHERE order_no = ? AND site_id = ?`
    )
    .bind(
      info.paidAt || nowIso(), nowIso(),
      info.tradeNo || '', info.paymentType || '', String(info.rtnCode || ''),
      String(info.rtnMsg || ''), Number(info.amount) || 0,
      String(orderNo).toUpperCase(), siteId(env)
    )
    .run();
}

/** ATM 取號 / 超商代碼取號：記下繳費資訊，狀態改為待繳費（尚未 paid） */
export async function setPendingPaymentInfo(env, orderNo, info) {
  const d = db(env);
  if (!d) throw new Error('SHOP_DB 未綁定');
  await d
    .prepare(
      `UPDATE orders SET
        status = ?, updated_at = ?,
        va_account = ?, payment_no = ?, expire_date = ?,
        ecpay_rtn_code = ?, ecpay_rtn_msg = ?
      WHERE order_no = ? AND site_id = ?`
    )
    .bind(
      info.status || 'pending', nowIso(),
      info.vaAccount || '', info.paymentNo || '', info.expireDate || '',
      String(info.rtnCode || ''), String(info.rtnMsg || ''),
      String(orderNo).toUpperCase(), siteId(env)
    )
    .run();
}

export async function setStatus(env, orderNo, status, rtnCode, rtnMsg) {
  const d = db(env);
  if (!d) throw new Error('SHOP_DB 未綁定');
  await d
    .prepare('UPDATE orders SET status = ?, updated_at = ?, ecpay_rtn_code = ?, ecpay_rtn_msg = ? WHERE order_no = ? AND site_id = ?')
    .bind(status, nowIso(), String(rtnCode || ''), String(rtnMsg || ''), String(orderNo).toUpperCase(), siteId(env))
    .run();
}

export async function logEvent(env, e) {
  const d = db(env);
  if (!d) return;
  try {
    await d
      .prepare(
        'INSERT INTO payment_events (site_id, order_no, source, rtn_code, rtn_msg, amount, trade_no, raw_json, created_at) VALUES (?,?,?,?,?,?,?,?,?)'
      )
      .bind(
        siteId(env), String(e.orderNo || ''), String(e.source || ''), String(e.rtnCode || ''),
        String(e.rtnMsg || ''), Number(e.amount) || 0, String(e.tradeNo || ''),
        JSON.stringify(e.raw || {}).slice(0, 8000), nowIso()
      )
      .run();
  } catch (err) {
    // log 失敗不可影響金流主流程
  }
}

/** 對外的訂單格式（不吐完整手機、不吐內部欄位） */
export function publicOrder(row) {
  if (!row) return null;
  let items = [];
  let receiver = {};
  try { items = JSON.parse(row.items_json || '[]'); } catch (e) { items = []; }
  try { receiver = JSON.parse(row.receiver_json || '{}'); } catch (e) { receiver = {}; }
  return {
    orderNo: row.order_no,
    createdAt: row.created_at,
    updatedAt: row.updated_at,
    status: row.status,
    statusLabel: statusLabel(row.status),
    inquiry: !!row.inquiry,
    items: items.slice(0, 60).map((it) => ({
      sku: it.sku, name: it.name, optionLabel: it.optionLabel || '',
      qty: it.qty, price: it.price,
    })),
    totals: {
      subtotal: row.subtotal, discount: row.discount,
      shipping: row.shipping, tax: row.tax, total: row.amount,
    },
    coupon: row.coupon || '',
    receiver: {
      name: receiver.name || '',
      email: receiver.email || '',
      phone: maskPhone(receiver.phone),
    },
    shipMethodName: row.ship_method_name || '',
    addressText: row.address_text || '',
    storeId: row.store_id || '',
    invoiceText: row.invoice_text || '',
    shipping: {
      status: row.ship_status || 'none',
      statusLabel: shipStatusLabel(row.ship_status),
      type: row.logistics_type || '',
      trackingNo: row.logistics_no || '',
      shippedAt: row.shipped_at || '',
      returnStatus: row.return_status || '',
      returnNo: row.return_no || '',
    },
    payment: {
      gateway: row.gateway || 'ecpay',
      subPayment: row.sub_payment || row.payment_method || '',
      method: row.payment_method || '',
      tradeNo: row.provider_trade_no || row.ecpay_trade_no || '',
      providerTradeNo: row.provider_trade_no || '',
      paymentType: row.ecpay_payment_type || '',
      paidAt: row.paid_at || '',
      vaAccount: row.va_account || '',
      paymentNo: row.payment_no || '',
      expireDate: row.expire_date || '',
      expireAt: row.expire_at || '',
      feeRate: row.fee_rate || 0,
      feeAmount: row.fee_amount || 0,
    },
  };
}

export function statusLabel(status) {
  switch (status) {
    case 'paid': return '已付款';
    case 'shipped': return '已出貨';
    case 'delivered': return '已送達';
    case 'refunded': return '已退款';
    case 'await_atm': return '已取號，待 ATM 轉帳';
    case 'await_cvs': return '已取號，待超商繳費';
    case 'failed': return '付款失敗';
    case 'cancelled': return '已取消';
    case 'inquiry': return '待報價';
    default: return '待付款';
  }
}

export function shipStatusLabel(s) {
  switch (s) {
    case 'pending_pickup': return '待出貨';
    case 'label_created': return '已建立物流單';
    case 'in_transit': return '物流運送中';
    case 'delivered': return '已送達';
    case 'returned': return '已退貨';
    case 'exception': return '物流異常';
    default: return '未安排';
  }
}
