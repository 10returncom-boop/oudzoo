// 多金流註冊表（第 32～37、41、43 項的架構層）
// 原則：金流商（gateway）與子付款方式（sub payment）分兩層記錄；
//       每個金流獨立開關與獨立 test/live，不互相影響；
//       國內／跨境用標籤，地區判斷只看標籤，新增金流不用改判斷邏輯。
//
// 注意：本檔只提供「選項與開關」，真正呼叫各金流商 API 的實作在各自的
//       _lib/<gateway>.js；未開通的金流不會出現在結帳頁，也不會被 checkout 接受。

import { getSetting } from './guard.js';

/** 子付款方式（第二層）：到期時數用來算 ATM／超商繳費期限 */
export const PAY_TYPES = {
  credit:   { label: '信用卡',     expireHours: 0,   feeRate: 0.0275 },
  atm:      { label: 'ATM 轉帳',   expireHours: 72,  feeRate: 0.0100 },
  cvs:      { label: '超商代碼',   expireHours: 72,  feeRate: 0.0130 },
  barcode:  { label: '超商條碼',   expireHours: 72,  feeRate: 0.0130 },
  linepay:  { label: 'LINE Pay',   expireHours: 0,   feeRate: 0.0230 },
  twpay:    { label: '台灣Pay',    expireHours: 0,   feeRate: 0.0150 },
  paypal:   { label: 'PayPal',     expireHours: 0,   feeRate: 0.0499 },
  stripe:   { label: '信用卡（Stripe）', expireHours: 0, feeRate: 0.0340 },
};

/**
 * 金流註冊表。kind：domestic（國內）／cross（跨境）。
 * defaultOpen：新站預設只有綠界開著，其餘一律關閉（第 35 項）。
 * implemented：本專案是否已有實際 API 實作（false 代表只有路由與開關骨架）。
 */
export const GATEWAYS = {
  ecpay:    { id: 'ecpay',    name: '綠界 ECPay',      kind: 'domestic', priority: 1, defaultOpen: true,  implemented: true,
              subs: ['credit', 'atm', 'cvs', 'barcode'], notifyPath: '/shop/api/ecpay/notify' },
  newebpay: { id: 'newebpay', name: '藍新 NewebPay',   kind: 'domestic', priority: 2, defaultOpen: false, implemented: false,
              subs: ['credit', 'atm', 'cvs'], notifyPath: '/shop/api/newebpay/notify' },
  linepay:  { id: 'linepay',  name: 'LINE Pay',        kind: 'domestic', priority: 3, defaultOpen: false, implemented: false,
              subs: ['linepay'], notifyPath: '/shop/api/linepay/confirm' },
  twpay:    { id: 'twpay',    name: '台灣Pay',          kind: 'domestic', priority: 4, defaultOpen: false, implemented: false,
              subs: ['twpay'], notifyPath: '/shop/api/twpay/notify' },
  paypal:   { id: 'paypal',   name: 'PayPal',          kind: 'cross',    priority: 5, defaultOpen: false, implemented: false,
              subs: ['paypal'], notifyPath: '/shop/api/paypal/webhook' },
  stripe:   { id: 'stripe',   name: 'Stripe',          kind: 'cross',    priority: 6, defaultOpen: false, implemented: false,
              subs: ['stripe'], notifyPath: '/shop/api/stripe/webhook' },
};

export const GATEWAY_IDS = Object.keys(GATEWAYS);

export function isCross(gatewayId) {
  const g = GATEWAYS[gatewayId];
  return !!g && g.kind === 'cross';
}

/** 子付款方式合法嗎（防止前端亂送） */
export function isSubAllowed(gatewayId, sub) {
  const g = GATEWAYS[gatewayId];
  return !!g && g.subs.indexOf(sub) >= 0;
}

/** 每個金流的開關與模式（D1 settings：gw_open_<id>、gw_mode_<id>） */
export async function gatewayStates(env) {
  const out = {};
  for (const id of GATEWAY_IDS) {
    const g = GATEWAYS[id];
    const openRaw = await getSetting(env, 'gw_open_' + id, g.defaultOpen ? '1' : '0');
    const modeRaw = await getSetting(env, 'gw_mode_' + id, id === 'ecpay' ? String(env.ECPAY_ENV || 'test') : 'test');
    out[id] = { ...g, open: String(openRaw) === '1', mode: String(modeRaw) === 'test' ? 'test' : 'live' };
  }
  return out;
}

/**
 * 依地區輸出可用付款方式（第 34 項）
 * country 由 Cloudflare 的 CF-IPCountry 提供；台灣（TW）不顯示跨境金流。
 * 回傳依 priority 排序，第一個就是預設付款選項（綠界優先）。
 */
export async function listPaymentOptions(env, country) {
  const states = await gatewayStates(env);
  const c = String(country || '').toUpperCase();
  const isTW = !c || c === 'TW';
  const list = [];
  for (const id of GATEWAY_IDS) {
    const g = states[id];
    if (!g.open) continue;
    if (g.kind === 'cross' && isTW) continue;   // 跨境金流只給海外
    if (g.kind === 'domestic' && !isTW) continue; // 國內金流只給台灣（避免海外刷不過）
    if (!g.implemented) continue;               // 只有骨架、沒有實作的先不顯示
    list.push({
      gateway: g.id,
      name: g.name,
      kind: g.kind,
      mode: g.mode,
      priority: g.priority,
      methods: g.subs.map((s) => ({ id: s, label: (PAY_TYPES[s] || {}).label || s })),
    });
  }
  list.sort((a, b) => a.priority - b.priority);
  return {
    country: c || 'TW',
    region: isTW ? 'domestic' : 'overseas',
    defaultGateway: list.length ? list[0].gateway : '',
    options: list,
  };
}

/** 手續費估算（第 33、42 項）：存進訂單，對帳時可直接看 */
export function estimateFee(gatewayId, sub, amount) {
  const t = PAY_TYPES[sub] || {};
  const rate = Number(t.feeRate) || 0;
  return { rate, amount: Math.round(Number(amount || 0) * rate) };
}

/** 繳費期限（第 38 項）：ATM／超商取號後 N 小時 */
export function expireAtFor(sub, fromDate) {
  const hours = (PAY_TYPES[sub] || {}).expireHours || 0;
  if (!hours) return '';
  const d = fromDate ? new Date(fromDate) : new Date();
  d.setHours(d.getHours() + hours);
  return d.toISOString();
}

/** 這筆子付款方式需要繳費期限嗎 */
export function needsExpiry(sub) {
  return ((PAY_TYPES[sub] || {}).expireHours || 0) > 0;
}
