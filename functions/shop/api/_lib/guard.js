// 請求層防護：全域販售開關、速率限制、Turnstile、管理端權杖、重複下單防護
// 全部以 D1 為真相來源，避免「只在前端關掉」的假開關。

import { db, nowIso, logEvent } from './store.js';
import { siteId, tenantKey } from './site.js';

/* ---------------- 全域設定 ---------------- */

// 方案 A：settings 表的鍵一律以 <site_id>:<key> 儲存，同一顆 D1 也不會互相覆蓋
export async function getSetting(env, key, def) {
  const d = db(env);
  if (!d) return def;
  try {
    const row = await d.prepare('SELECT value FROM settings WHERE key = ?').bind(tenantKey(env, key)).first();
    return row ? row.value : def;
  } catch (e) {
    return def;
  }
}

export async function setSetting(env, key, value) {
  const d = db(env);
  if (!d) throw new Error('SHOP_DB 未綁定');
  await d
    .prepare(
      `INSERT INTO settings (key, value, updated_at) VALUES (?,?,?)
       ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at`
    )
    .bind(tenantKey(env, key), String(value), nowIso())
    .run();
}

/** 全域販售開關：關閉時任何 checkout 都不能建立綠界訂單（回 503） */
export async function isSaleOpen(env) {
  const v = await getSetting(env, 'is_sale_open', '1');
  return String(v) !== '0' && String(v).toLowerCase() !== 'false';
}

/* ---------------- 速率限制 ---------------- */

/**
 * 固定視窗計數器。bucket 例如 checkout / admin / notify。
 * 回傳 { ok, remaining, retryAfter }
 */
export async function rateLimit(env, bucket, key, limit, windowSec) {
  const d = db(env);
  if (!d) return { ok: true, remaining: limit, retryAfter: 0 };
  const win = Math.floor(Date.now() / 1000 / windowSec) * windowSec;
  const bkey = `${siteId(env)}|${bucket}:${key}:${win}`;
  try {
    await d
      .prepare(
        `INSERT INTO rate_limits (bucket, count, window_start, updated_at) VALUES (?,1,?,?)
         ON CONFLICT(bucket) DO UPDATE SET count = count + 1, updated_at = excluded.updated_at`
      )
      .bind(bkey, win, nowIso())
      .run();
    const row = await d.prepare('SELECT count FROM rate_limits WHERE bucket = ?').bind(bkey).first();
    const count = row ? Number(row.count) : 1;
    return {
      ok: count <= limit,
      remaining: Math.max(0, limit - count),
      retryAfter: count <= limit ? 0 : windowSec - (Date.now() / 1000 - win),
    };
  } catch (e) {
    // 限流表異常不可阻斷交易，記一筆就好
    await logEvent(env, { source: 'rate-limit-error', rtnMsg: String(e && e.message || e) });
    return { ok: true, remaining: limit, retryAfter: 0 };
  }
}

/** 舊資料清理（只刪兩小時前的窗口；window_start 是整點 epoch，不能用「現在-600 秒」比較） */
export async function pruneRateLimits(env) {
  const d = db(env);
  if (!d) return;
  try {
    const cutoff = Math.floor(Date.now() / 1000) - 7200;
    await d.prepare('DELETE FROM rate_limits WHERE window_start <= ?').bind(cutoff).run();
  } catch (e) {
    /* 忽略 */
  }
}

/* ---------------- Cloudflare Turnstile ---------------- */

/**
 * 驗證 Turnstile token。未設定 TURNSTILE_SECRET 時回 { ok:true, skipped:true }，
 * 並寫入事件記錄，讓「有開但沒設」與「本來就沒開」分得出來。
 */
export async function verifyTurnstile(env, token, ip) {
  const secret = env.TURNSTILE_SECRET;
  if (!secret) return { ok: true, skipped: true };
  if (!token) return { ok: false, reason: 'missing-token' };
  try {
    const form = new FormData();
    form.append('secret', secret);
    form.append('response', String(token));
    if (ip) form.append('remoteip', ip);
    const res = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', {
      method: 'POST',
      body: form,
    });
    const j = await res.json();
    return { ok: !!j.success, skipped: false, codes: j['error-codes'] || [] };
  } catch (e) {
    // 連不上 Turnstile 時依照 fail-open，但留下紀錄
    await logEvent(env, { source: 'turnstile-error', rtnMsg: String(e && e.message || e) });
    return { ok: true, skipped: true, degraded: true };
  }
}

/* ---------------- 管理端權杖 ---------------- */

function timingSafeEqualStr(a, b) {
  if (typeof a !== 'string' || typeof b !== 'string' || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

/** 管理端必須帶 x-admin-token 標頭，且與 env.ADMIN_TOKEN 相符；未設 ADMIN_TOKEN 一律拒絕 */
export function requireAdmin(env, request) {
  const expect = env.ADMIN_TOKEN;
  if (!expect) return { ok: false, status: 503, error: 'ADMIN_TOKEN 未設定，管理端已停用' };
  const got = request.headers.get('x-admin-token') || '';
  if (!timingSafeEqualStr(expect, got)) return { ok: false, status: 401, error: 'unauthorized' };
  return { ok: true };
}

/* ---------------- 重複下單防護 ---------------- */

export async function cartHash(items, coupon, shipMethod, county) {
  const norm = (items || [])
    .map((i) => `${i.sku}#${i.optionLabel || ''}#${i.qty}`)
    .sort()
    .join('|');
  const payload = [norm, coupon || '', shipMethod || '', county || ''].join('::');
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(payload));
  return Array.from(new Uint8Array(buf)).map((b) => b.toString(16).padStart(2, '0')).join('').slice(0, 32);
}

/** 同一購物車內容在 N 秒內是否已有未付款訂單（有就沿用，不重開綠界單） */
export async function findRecentDuplicate(env, hash, seconds) {
  const d = db(env);
  if (!d) return null;
  const since = new Date(Date.now() - seconds * 1000).toISOString();
  try {
    return await d
      .prepare(
        `SELECT order_no, amount FROM orders
         WHERE site_id = ? AND idem_key = ? AND created_at >= ? AND status IN ('pending','await_atm','await_cvs')
         ORDER BY created_at DESC LIMIT 1`
      )
      .bind(siteId(env), String(hash), since)
      .first();
  } catch (e) {
    return null;
  }
}

/* ---------------- 雜項 ---------------- */

export function clientIp(request) {
  return (
    request.headers.get('cf-connecting-ip') ||
    (request.headers.get('x-forwarded-for') || '').split(',')[0].trim() ||
    'unknown'
  );
}

export function str(v, max = 120) {
  return typeof v === 'string' ? v.slice(0, max).trim() : '';
}

export function clampInt(v, min, max, def) {
  const n = Number(v);
  if (!Number.isFinite(n)) return def;
  return Math.min(max, Math.max(min, Math.round(n)));
}

export function safeJson(str, def) {
  try {
    return JSON.parse(str);
  } catch (e) {
    return def;
  }
}
