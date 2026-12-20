// 物流作業：建立物流單、填單號、標記出貨／送達／退貨
// 所有動作都經過狀態機檢查，且「未付款不得列單」在這一層強制執行。

import { db, nowIso, getOrder, logEvent } from './store.js';
import { assertShipTransition, assertTransition } from './state.js';
import { createShippingOrder } from './logistics.js';
import { sendShippedMail } from './mail.js';
import { siteId } from './site.js';

function d1(env) {
  const x = db(env);
  if (!x) throw new Error('SHOP_DB 未綁定');
  return x;
}

export async function getShipment(env, orderNo) {
  return await d1(env)
    .prepare('SELECT * FROM shipments WHERE order_no = ? AND site_id = ? ORDER BY id DESC LIMIT 1')
    .bind(String(orderNo).toUpperCase(), siteId(env))
    .first();
}

async function upsertShipment(env, orderNo, patch) {
  const d = d1(env);
  const now = nowIso();
  const exist = await getShipment(env, orderNo);
  if (!exist) {
    await d
      .prepare(
        `INSERT INTO shipments (site_id, order_no, provider, type, status, tracking_no, logistics_id, note, error, payload_json, created_at, updated_at)
         VALUES (?,?,?,?,?,?,?,?,?,?,?,?)`
      )
      .bind(
        siteId(env), String(orderNo).toUpperCase(), patch.provider || '', patch.type || '',
        patch.status || 'none', patch.trackingNo || '', patch.logisticsId || '',
        patch.note || '', patch.error || '', (patch.payload || '').slice(0, 4000), now, now
      )
      .run();
  } else {
    await d
      .prepare(
        `UPDATE shipments SET status = ?, tracking_no = COALESCE(NULLIF(?,''), tracking_no),
           logistics_id = COALESCE(NULLIF(?,''), logistics_id), note = ?, error = ?,
           payload_json = COALESCE(NULLIF(?,''), payload_json), updated_at = ?
         WHERE id = ? AND site_id = ?`
      )
      .bind(
        patch.status || exist.status, patch.trackingNo || '', patch.logisticsId || '',
        patch.note !== undefined ? patch.note : exist.note,
        patch.error !== undefined ? patch.error : exist.error,
        patch.payload || '', nowIso(), exist.id, siteId(env)
      )
      .run();
  }
  return await getShipment(env, orderNo);
}

async function setOrderShipFields(env, orderNo, f) {
  const d = d1(env);
  const now = nowIso();
  await d
    .prepare(
      `UPDATE orders SET
        status = CASE WHEN ? <> '' THEN ? ELSE status END,
        ship_status = COALESCE(NULLIF(?,''), ship_status),
        logistics_type = COALESCE(NULLIF(?,''), logistics_type),
        logistics_no = COALESCE(NULLIF(?,''), logistics_no),
        shipped_at = CASE WHEN ? = 1 THEN COALESCE(shipped_at, ?) ELSE shipped_at END,
        returned_at = CASE WHEN ? = 1 THEN COALESCE(returned_at, ?) ELSE returned_at END,
        return_reason = COALESCE(NULLIF(?,''), return_reason),
        return_no = COALESCE(NULLIF(?,''), return_no),
        return_status = COALESCE(NULLIF(?,''), return_status),
        logistics_note = COALESCE(NULLIF(?,''), logistics_note),
        updated_at = ?
      WHERE order_no = ? AND site_id = ?`
    )
    .bind(
      f.status || '', f.status || '', f.shipStatus || '', f.type || '', f.trackingNo || '',
      f.markShipped ? 1 : 0, now,
      f.markReturned ? 1 : 0, now,
      f.returnReason || '', f.returnNo || '', f.returnStatus || '', f.logisticsNote || '',
      now, String(orderNo).toUpperCase(), siteId(env)
    )
    .run();
}

/** 建立物流單：只有已付款（paid / shipped / delivered 之外的新單）可以列單 */
export async function createLabel(env, orderNo, opts = {}) {
  const order = await getOrder(env, orderNo);
  if (!order) throw new Error('查無訂單 ' + orderNo);
  if (order.status !== 'paid') throw new Error('訂單尚未付款（狀態 ' + order.status + '），不得產生物流單');
  if (opts.type) order.logistics_type = opts.type;
  if (opts.storeId) order.store_id = opts.storeId;

  const exist = await getShipment(env, orderNo);
  if (exist && exist.tracking_no && exist.status !== 'returned') {
    assertShipTransition(exist.status, 'label_created');
  } else {
    assertShipTransition((exist && exist.status) || 'none', 'label_created');
  }

  const r = await createShippingOrder(env, order);
  await upsertShipment(env, orderNo, {
    provider: r.mode === 'api' ? 'ecpay-logistics' : 'manual',
    type: String(order.logistics_type || '').toUpperCase(),
    status: r.ok ? (r.trackingNo ? 'label_created' : 'pending_pickup') : 'exception',
    trackingNo: r.trackingNo, logisticsId: r.logisticsId,
    error: r.error || '', payload: r.raw || '',
    note: r.mode === 'manual' ? '人工模式：請至物流商後台建單後回填單號' : '',
  });
  await setOrderShipFields(env, orderNo, {
    shipStatus: r.ok ? (r.trackingNo ? 'label_created' : 'pending_pickup') : 'exception',
    type: String(order.logistics_type || '').toUpperCase(),
    trackingNo: r.trackingNo,
    logisticsNote: r.error || '',
  });
  await logEvent(env, { orderNo, source: 'logistics-create', rtnMsg: r.ok ? `mode=${r.mode}` : r.error, raw: { type: order.logistics_type } });
  return r;
}

/** 人工回填物流單號 */
export async function setTracking(env, orderNo, trackingNo, note) {
  const order = await getOrder(env, orderNo);
  if (!order) throw new Error('查無訂單 ' + orderNo);
  if (order.status !== 'paid' && order.status !== 'shipped') {
    throw new Error('只有已付款訂單可以設定物流單號（目前 ' + order.status + '）');
  }
  const exist = await getShipment(env, orderNo);
  const from = (exist && exist.status) || 'none';
  assertShipTransition(from, 'label_created');
  await upsertShipment(env, orderNo, { status: 'label_created', trackingNo, note: note || '' });
  await setOrderShipFields(env, orderNo, { shipStatus: 'label_created', trackingNo, logisticsNote: note || '' });
  await logEvent(env, { orderNo, source: 'logistics-tracking', rtnMsg: 'tracking=' + trackingNo });
  return { ok: true, trackingNo };
}

/** 標記已出貨（寄出通知信） */
export async function markShipped(env, orderNo, trackingNo) {
  const order = await getOrder(env, orderNo);
  if (!order) throw new Error('查無訂單 ' + orderNo);
  assertTransition(order.status, 'shipped');
  const exist = await getShipment(env, orderNo);
  const shipFrom = (exist && exist.status) || 'none';
  if (shipFrom === 'none') assertShipTransition('none', 'pending_pickup');
  assertShipTransition(shipFrom === 'none' ? 'pending_pickup' : shipFrom, 'in_transit');

  await upsertShipment(env, orderNo, { status: 'in_transit', trackingNo: trackingNo || '' });
  await setOrderShipFields(env, orderNo, {
    status: 'shipped', shipStatus: 'in_transit',
    trackingNo: trackingNo || (exist && exist.tracking_no) || '',
    markShipped: true,
  });
  const mail = await sendShippedMail(env, order, { trackingNo: trackingNo || (exist && exist.tracking_no) || '' });
  await logEvent(env, { orderNo, source: 'logistics-shipped', rtnMsg: mail.sent ? 'mail sent' : 'mail skipped: ' + mail.reason });
  return { ok: true, mail };
}

export async function markDelivered(env, orderNo) {
  const order = await getOrder(env, orderNo);
  if (!order) throw new Error('查無訂單 ' + orderNo);
  assertTransition(order.status, 'delivered');
  const exist = await getShipment(env, orderNo);
  assertShipTransition((exist && exist.status) || 'in_transit', 'delivered');
  await upsertShipment(env, orderNo, { status: 'delivered' });
  await setOrderShipFields(env, orderNo, { status: 'delivered', shipStatus: 'delivered' });
  await logEvent(env, { orderNo, source: 'logistics-delivered', rtnMsg: 'delivered' });
  return { ok: true };
}

/** 退貨：記錄原因、退貨單號、退貨狀態 */
export async function markReturned(env, orderNo, { reason, returnNo, logisticsCancel }) {
  const order = await getOrder(env, orderNo);
  if (!order) throw new Error('查無訂單 ' + orderNo);
  const exist = await getShipment(env, orderNo);
  const shipFrom = (exist && exist.status) || 'none';
  assertShipTransition(shipFrom, 'returned');

  const hasLabel = !!(exist && (exist.tracking_no || exist.logistics_id));
  if (hasLabel && logisticsCancel !== true) {
    throw new Error('此單已建立物流單（' + (exist.tracking_no || exist.logistics_id) + '），請先至物流商取消或辦理退件，並帶 logisticsCancel=true 再標記退貨');
  }

  await upsertShipment(env, orderNo, {
    status: 'returned',
    note: [exist && exist.note, '退貨原因：' + (reason || '')].filter(Boolean).join(' / '),
  });
  await setOrderShipFields(env, orderNo, {
    shipStatus: 'returned', markReturned: true,
    returnReason: reason || '', returnNo: returnNo || '', returnStatus: 'returned',
  });
  await logEvent(env, { orderNo, source: 'logistics-returned', rtnMsg: reason || '', raw: { returnNo: returnNo || '', logisticsCancel: !!logisticsCancel } });
  return { ok: true, hasLabel };
}

/** 取消訂單：已建物流單時必須明確確認 */
export async function cancelOrder(env, orderNo, { reason, logisticsCancel }) {
  const order = await getOrder(env, orderNo);
  if (!order) throw new Error('查無訂單 ' + orderNo);
  const exist = await getShipment(env, orderNo);
  const hasLabel = !!(exist && (exist.tracking_no || exist.logistics_id));
  if (hasLabel && logisticsCancel !== true) {
    throw new Error('此單已建立物流單，取消前請先至物流商取消出貨，並帶 logisticsCancel=true');
  }
  assertTransition(order.status, 'cancelled');
  const d = d1(env);
  await d
    .prepare('UPDATE orders SET status = ?, cancelled_at = ?, cancel_reason = ?, updated_at = ? WHERE order_no = ? AND site_id = ?')
    .bind('cancelled', nowIso(), String(reason || ''), nowIso(), String(orderNo).toUpperCase(), siteId(env))
    .run();
  await logEvent(env, { orderNo, source: 'order-cancelled', rtnMsg: reason || '' });
  return { ok: true, hasLabel };
}

/** 退款（需已付款；退款動作本身在綠界後台執行，這裡只改帳面狀態） */
export async function refundOrder(env, orderNo, { reason, amount }) {
  const order = await getOrder(env, orderNo);
  if (!order) throw new Error('查無訂單 ' + orderNo);
  assertTransition(order.status, 'refunded');
  const d = d1(env);
  await d
    .prepare('UPDATE orders SET status = ?, refunded_at = ?, refund_amount = ?, refund_reason = ?, updated_at = ? WHERE order_no = ? AND site_id = ?')
    .bind('refunded', nowIso(), Number(amount) || Number(order.amount) || 0, String(reason || ''), nowIso(), String(orderNo).toUpperCase(), siteId(env))
    .run();
  await logEvent(env, { orderNo, source: 'order-refunded', amount: Number(amount) || 0, rtnMsg: reason || '' });
  return { ok: true };
}
