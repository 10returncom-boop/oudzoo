// GET /shop/api/orders/:orderNo?email=xxx
// 從 D1 取回訂單（需 Email 比對，避免知道編號就能看別人的收件資訊）
// 付款狀態以此為準；前端本機紀錄只是快取。

import { json, getOrder, publicOrder } from '../_lib/store.js';

export async function onRequestGet({ request, env, params }) {
  const orderNo = String((params && params.orderNo) || '').toUpperCase();
  if (!/^SK\d{6}[A-Z0-9]{4}$/.test(orderNo)) return json({ ok: false, error: 'bad orderNo' }, 400);

  const email = (new URL(request.url).searchParams.get('email') || '').trim().toLowerCase();
  if (!email) return json({ ok: false, error: 'need email' }, 400);

  let row;
  try {
    row = await getOrder(env, orderNo);
  } catch (e) {
    return json({ ok: false, error: 'D1 未綁定或查詢失敗：' + e.message }, 501);
  }
  if (!row) return json({ ok: false, error: 'not found' }, 404);

  let owner = '';
  try {
    owner = String((JSON.parse(row.receiver_json || '{}') || {}).email || '').toLowerCase();
  } catch (e) {
    owner = '';
  }
  if (owner !== email) return json({ ok: false, error: 'not found' }, 404);

  return json({ ok: true, order: publicOrder(row) });
}

export async function onRequestPost() {
  return json({ ok: false, error: 'method not allowed' }, 405);
}
