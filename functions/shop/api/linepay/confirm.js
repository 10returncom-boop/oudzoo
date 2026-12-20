// POST /shop/api/linepay/confirm
// LINE Pay 確認／回呼（第 43 項：獨立路由、獨立簽章驗證，不與其他金流共用邏輯）
//
// 現況：骨架已預留、尚未開通。原因：需要 Channel ID／Channel Secret Key。
// 未開通前一律回 501，避免任何來源被當成有效通知而改動 D1 訂單狀態。

import { json, logEvent } from '../_lib/store.js';
import { gatewayStates } from '../_lib/gateways.js';

export async function onRequestPost({ request, env }) {
  const gws = await gatewayStates(env);
  if (!gws.linepay.open || !gws.linepay.implemented) {
    try { await logEvent(env, { source: 'linepay-notify-rejected', rtnMsg: 'gateway disabled' }); } catch (e) {}
    return json({ ok: false, error: 'LINE Pay 尚未開通（缺 Channel ID／Channel Secret Key）' }, 501);
  }
  // TODO(開通時)：驗簽 → 比對訂單號與金額 → 更新 D1 → 依各金流規格回傳成功碼
  return json({ ok: false, error: 'not implemented' }, 501);
}

export async function onRequest() {
  return json({ ok: false, error: 'method not allowed' }, 405);
}
