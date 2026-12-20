// 多租戶（方案 A：全站群共用一顆 D1，用 site_id 分租）
// 每個 Pages 專案設定 SITE_ID（plain_text），例如 331.today、audizoo.com。
// 所有 tenant 資料（訂單、事件、設定、限流）都帶 site_id，查詢時一律過濾，
// 避免 A 站讀到 B 站的訂單或開關。

export function siteId(env) {
  const v = String((env && env.SITE_ID) || '').trim().toLowerCase();
  return v || 'unknown-site';
}

/** 設定表的鍵前綴：settings 表用 <site_id>:<key> 當主鍵，不需要重建資料表 */
export function tenantKey(env, key) {
  return siteId(env) + ':' + String(key);
}
