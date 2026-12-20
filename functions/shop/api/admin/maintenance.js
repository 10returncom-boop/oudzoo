// POST /shop/api/admin/maintenance
// 逾期未付款清理（第 38 項）：ATM／超商取號後超過 expire_at 仍未付款 → 自動取消、寫事件。
//
// 為什麼要手動觸發：Cloudflare Pages Functions 沒有 cron，定時要靠
//   ① 另外一支 Worker 的 scheduled handler（cron trigger）
//   ② 或外部排程（GitHub Actions / cron-job.org）每 15 分鐘打一次這支 API
// 這支 API 需 x-admin-token，回傳處理筆數，可安全重複呼叫（idempotent）。
// 方案 A 多租戶：只處理本站（SITE_ID）的訂單。

import { db, json, logEvent } from '../_lib/store.js';
import { requireAdmin, rateLimit, clientIp } from '../_lib/guard.js';
import { siteId } from '../_lib/site.js';

export async function onRequestPost({ request, env }) {
  const auth = requireAdmin(env, request);
  if (!auth.ok) return json({ ok: false, error: auth.error }, auth.status);

  const rl = await rateLimit(env, 'admin', clientIp(request), 60, 3600);
  if (!rl.ok) return json({ ok: false, error: 'too many requests' }, 429);

  const d = db(env);
  if (!d) return json({ ok: false, error: 'SHOP_DB 未綁定' }, 501);

  const now = new Date().toISOString();
  const sid = siteId(env);
  let expired = [];
  try {
    const r = await d
      .prepare(
        `SELECT order_no, status, gateway, sub_payment, expire_at, amount FROM orders
         WHERE site_id = ? AND status IN ('pending','await_atm','await_cvs')
           AND expire_at <> '' AND expire_at IS NOT NULL AND expire_at < ?
         ORDER BY expire_at ASC LIMIT 200`
      )
      .bind(sid, now)
      .all();
    expired = r.results || r || [];
  } catch (e) {
    return json({ ok: false, error: 'query failed: ' + e.message }, 500);
  }

  const done = [];
  for (const row of expired) {
    try {
      await d
        .prepare("UPDATE orders SET status = 'cancelled', updated_at = ?, admin_note = COALESCE(admin_note,'') || '｜逾期未付款自動取消' WHERE order_no = ? AND site_id = ?")
        .bind(now, row.order_no, sid)
        .run();
      await logEvent(env, {
        orderNo: row.order_no,
        source: 'expire-cancel',
        rtnMsg: 'expired at ' + (row.expire_at || ''),
        amount: row.amount,
        raw: { gateway: row.gateway, sub: row.sub_payment },
      });
      done.push(row.order_no);
    } catch (e) {
      // 單筆失敗不影響其他筆
    }
  }

  return json({ ok: true, siteId: sid, checkedAt: now, expiredCount: done.length, orders: done });
}

export async function onRequestGet({ request, env }) {
  const auth = requireAdmin(env, request);
  if (!auth.ok) return json({ ok: false, error: auth.error }, auth.status);
  const d = db(env);
  if (!d) return json({ ok: false, error: 'SHOP_DB 未綁定' }, 501);
  const now = new Date().toISOString();
  const r = await d
    .prepare(
      `SELECT order_no, status, gateway, sub_payment, expire_at, amount FROM orders
       WHERE site_id = ? AND status IN ('pending','await_atm','await_cvs')
         AND expire_at <> '' AND expire_at IS NOT NULL
       ORDER BY expire_at ASC LIMIT 50`
    )
    .bind(siteId(env))
    .all();
  return json({ ok: true, siteId: siteId(env), now, upcoming: (r.results || r || []) });
}

export async function onRequest() {
  return json({ ok: false, error: 'method not allowed' }, 405);
}
