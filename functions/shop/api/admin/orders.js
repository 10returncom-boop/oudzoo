// GET /shop/api/admin/orders
// 後台訂單清單與 CSV 匯出（需要 x-admin-token，且 ADMIN_TOKEN 必須存在）
//   ?limit=100&status=paid&since=2026-11-01&format=csv
// CSV 內含物流資訊：收件資料、物流方式、運費、物流單號、物流狀態（給物流商對單用）

import { db, json, text, publicOrder } from '../_lib/store.js';
import { requireAdmin, rateLimit, clientIp } from '../_lib/guard.js';
import { shipStatusLabel, statusLabel } from '../_lib/store.js';
import { siteId } from '../_lib/site.js';

const CSV_FIELDS = [
  ['order_no', '訂單編號'], ['created_at', '建立時間'], ['status_label', '訂單狀態'],
  ['gateway', '金流商'], ['gateway_name', '金流商名稱'], ['sub_payment', '子付款方式'],
  ['provider_trade_no', '金流端訂單號'], ['fee_rate', '手續費率'], ['fee_amount', '手續費'],
  ['settle_date', '撥款日期'], ['dispute_no', '爭議編號'], ['expire_at', '繳費期限'],
  ['receiver_name', '收件人'], ['receiver_phone', '手機'], ['receiver_email', 'Email'],
  ['address_text', '地址／門市'], ['store_id', '門市代號'],
  ['ship_method_name', '物流方式'], ['logistics_type', '物流代號'], ['logistics_no', '物流單號'],
  ['ship_status_label', '物流狀態'], ['shipped_at', '出貨時間'],
  ['return_status', '退貨狀態'], ['return_no', '退貨單號'], ['return_reason', '退貨原因'],
  ['subtotal', '小計'], ['discount', '折扣'], ['shipping', '運費'], ['tax', '稅'], ['amount', '總額'],
  ['coupon', '優惠券'], ['payment_method', '付款方式'], ['ecpay_trade_no', '綠界交易號'],
  ['paid_at', '付款時間'], ['note', '客戶備註'], ['admin_note', '內部備註'],
  ['items', '商品明細'],
];

function csvCell(v) {
  const s = String(v == null ? '' : v).replace(/\r?\n/g, ' ');
  return /[",]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
}

export async function onRequestGet({ request, env }) {
  const auth = requireAdmin(env, request);
  if (!auth.ok) return json({ ok: false, error: auth.error }, auth.status);

  const rl = await rateLimit(env, 'admin', clientIp(request), 120, 3600);
  if (!rl.ok) return json({ ok: false, error: 'too many requests' }, 429);

  const d = db(env);
  if (!d) return json({ ok: false, error: 'SHOP_DB 未綁定' }, 501);

  const url = new URL(request.url);
  const limit = Math.min(500, Math.max(1, Number(url.searchParams.get('limit')) || 100));
  const status = (url.searchParams.get('status') || '').trim();
  const since = (url.searchParams.get('since') || '').trim();
  const format = (url.searchParams.get('format') || 'json').toLowerCase();

  let sql = 'SELECT * FROM orders WHERE site_id = ?';
  const binds = [siteId(env)];
  if (status) { sql += ' AND status = ?'; binds.push(status); }
  if (since) { sql += ' AND created_at >= ?'; binds.push(since); }
  sql += ' ORDER BY created_at DESC LIMIT ?';
  binds.push(limit);

  let rows = [];
  try {
    const stmt = d.prepare(sql);
    rows = await stmt.bind(...binds).all();
  } catch (e) {
    return json({ ok: false, error: 'query failed: ' + e.message }, 500);
  }

  const list = (rows.results || rows || []).map((r) => ({
    ...publicOrder(r),
    logistics: {
      type: r.logistics_type || '',
      no: r.logistics_no || '',
      status: r.ship_status || 'none',
      statusLabel: shipStatusLabel(r.ship_status),
      shippedAt: r.shipped_at || '',
    },
    adminNote: r.admin_note || '',
    note: r.note || '',
    statusText: statusLabel(r.status),
  }));

  if (format === 'csv') {
    const head = CSV_FIELDS.map((f) => csvCell(f[1])).join(',');
    const lines = (rows.results || rows || []).map((r) => {
      let items = [];
      try { items = JSON.parse(r.items_json || '[]'); } catch (e) { items = []; }
      const map = {
        order_no: r.order_no, created_at: r.created_at, status_label: statusLabel(r.status),
        gateway: r.gateway || 'ecpay', gateway_name: gatewayName(r.gateway),
        sub_payment: r.sub_payment || r.payment_method, provider_trade_no: r.provider_trade_no || r.ecpay_trade_no,
        fee_rate: r.fee_rate, fee_amount: r.fee_amount, settle_date: r.settle_date,
        dispute_no: r.dispute_no, expire_at: r.expire_at,
        receiver_name: safeReceiver(r).name, receiver_phone: safeReceiver(r).phone,
        receiver_email: safeReceiver(r).email, address_text: r.address_text, store_id: r.store_id,
        ship_method_name: r.ship_method_name, logistics_type: r.logistics_type, logistics_no: r.logistics_no,
        ship_status_label: shipStatusLabel(r.ship_status), shipped_at: r.shipped_at,
        return_status: r.return_status, return_no: r.return_no, return_reason: r.return_reason,
        subtotal: r.subtotal, discount: r.discount, shipping: r.shipping, tax: r.tax, amount: r.amount,
        coupon: r.coupon, payment_method: r.payment_method, ecpay_trade_no: r.ecpay_trade_no,
        paid_at: r.paid_at, note: r.note, admin_note: r.admin_note,
        items: items.map((i) => `${i.name}(${i.optionLabel || ''}) x${i.qty}`).join(' / '),
      };
      return CSV_FIELDS.map((f) => csvCell(map[f[0]])).join(',');
    });
    const csv = '\ufeff' + [head, ...lines].join('\r\n');
    const fname = `orders-${new Date().toISOString().slice(0, 10)}.csv`;
    return new Response(csv, {
      status: 200,
      headers: {
        'content-type': 'text/csv; charset=utf-8',
        'content-disposition': `attachment; filename="${fname}"`,
        'cache-control': 'no-store',
      },
    });
  }

  return json({ ok: true, count: list.length, orders: list });
}

function safeReceiver(r) {
  try { return JSON.parse(r.receiver_json || '{}'); } catch (e) { return {}; }
}

const GW_NAMES = {
  ecpay: '綠界 ECPay', newebpay: '藍新 NewebPay', linepay: 'LINE Pay',
  twpay: '台灣Pay', paypal: 'PayPal', stripe: 'Stripe',
};
function gatewayName(id) { return GW_NAMES[String(id || 'ecpay')] || String(id || ''); }
