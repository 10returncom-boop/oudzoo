// POST /shop/api/newebpay/notify
// 藍新 NewebPay 回呼（第 43 項：獨立路由、獨立簽章驗證，不與綠界共用邏輯）
//
// 現況：骨架已預留、尚未開通。原因：需要 NewebPay 商店 MerKey／MerIV 與商店代號，
// 且回呼內容是 AES-256-CBC 加密的 TradeInfo，驗簽要用 SubtleCrypto 解密後再比對
// TradeSha（SHA256）。未開通前一律回 501，避免任何來源被當成有效通知而改動訂單。

import { json } from '../_lib/store.js';
import { gatewayStates } from '../_lib/gateways.js';
import { logEvent } from '../_lib/store.js';

export async function onRequestPost({ request, env }) {
  const gws = await gatewayStates(env);
  if (!gws.newebpay.open || !gws.newebpay.implemented) {
    try { await logEvent(env, { source: 'newebpay-notify-rejected', rtnMsg: 'gateway disabled' }); } catch (e) {}
    return json({ ok: false, error: 'NewebPay 尚未開通（缺 MerKey／MerIV）' }, 501);
  }
  // TODO(開通時)：驗 TradeSha → 解密 TradeInfo → 比對 MerchantOrderNo／金額 → 更新 D1 → 回 200
  return json({ ok: false, error: 'not implemented' }, 501);
}

export async function onRequest() {
  return json({ ok: false, error: 'method not allowed' }, 405);
}
