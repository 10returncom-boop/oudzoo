/* ============================================================
 * 共用金流註冊表（Pages Functions 專用）
 * 六家金流：綠界 / 藍新 / LINE Pay / 台灣Pay / PayPal / Stripe
 * 原則：每一家都有「名額」，但只有實作完成且金鑰齊備者才真的能收款。
 * 開關：環境變數 SHOP_SALE_OPEN 必須為 "1" 才處理結帳；未設 = 關閉收單。
 * ============================================================ */

export const SALE_ENV_KEY = 'SHOP_SALE_OPEN';

/** 站台是否開放收單（預設關閉；這是唯一判斷來源，前端不得自行判斷） */
export function isSaleOpen(env) {
  return String(env && env[SALE_ENV_KEY] || '') === '1';
}

export const GATEWAYS = [
  { id: 'ecpay',    name: '綠界 ECPay',   subs: ['credit', 'atm', 'cvs'],     implemented: true  },
  { id: 'newebpay', name: '藍新 NewebPay', subs: ['credit', 'atm', 'cvs'],   implemented: false },
  { id: 'linepay',  name: 'LINE Pay',     subs: ['linepay'],                 implemented: true  },
  { id: 'twpay',    name: '台灣Pay',      subs: ['twpay'],                   implemented: false },
  { id: 'paypal',   name: 'PayPal',       subs: ['paypal'],                  implemented: false },
  { id: 'stripe',   name: 'Stripe',       subs: ['stripe'],                  implemented: false },
];

export const SUB_LABELS = {
  credit: '信用卡', atm: 'ATM 轉帳', cvs: '超商代碼',
  linepay: 'LINE Pay', twpay: '台灣Pay', paypal: 'PayPal', stripe: '信用卡（Stripe）',
};

/** 各金流的環境變數需求（缺一就不能開） */
export const GATEWAY_KEYS = {
  ecpay: ['ECPAY_MERCHANT_ID', 'ECPAY_HASH_KEY', 'ECPAY_HASH_IV'],
  newebpay: ['NEWEBPAY_MERCHANT_ID', 'NEWEBPAY_HASH_KEY', 'NEWEBPAY_HASH_IV'],
  linepay: ['LINEPAY_CHANNEL_ID', 'LINEPAY_CHANNEL_SECRET'],
  twpay: ['TWPAY_MERCHANT_ID', 'TWPAY_HASH_KEY'],
  paypal: ['PAYPAL_CLIENT_ID', 'PAYPAL_CLIENT_SECRET'],
  stripe: ['STRIPE_SECRET_KEY', 'STRIPE_WEBHOOK_SECRET'],
};

export function missingKeys(env, id) {
  const need = GATEWAY_KEYS[id] || [];
  return need.filter((k) => !env || !env[k]);
}

/** 這一站現在「真的可用」的付款方式（金鑰齊、實作完成、且已開收單） */
export function availableMethods(env, enabled) {
  if (!isSaleOpen(env)) return [];
  const open = Array.isArray(enabled) ? enabled : ['ecpay'];
  return GATEWAYS.filter((g) => open.includes(g.id) && g.implemented && missingKeys(env, g.id).length === 0)
    .flatMap((g) => g.subs.map((s) => ({ gateway: g.id, sub: s, label: SUB_LABELS[s] || s })));
}

/* ---------------- 綠界 CheckMacValue ---------------- */

const enc = (v) => encodeURIComponent(String(v))
  .replace(/%20/g, '+')
  .replace(/'/g, '%27')
  .replace(/~/g, '%7e')
  .toLowerCase();

export function ecpayCheckMac(params, hashKey, hashIV) {
  const entries = Object.keys(params)
    .filter((k) => k !== 'CheckMacValue' && params[k] !== undefined && params[k] !== null)
    .sort((a, b) => a.toLowerCase().localeCompare(b.toLowerCase()))
    .map((k) => `${k}=${params[k]}`)
    .join('&');
  const raw = `HashKey=${hashKey}&${entries}&HashIV=${hashIV}`;
  const encoded = enc(raw);
  return sha256Upper(encoded);
}

async function sha256Upper(text) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('').toUpperCase();
}

export async function ecpayVerify(params, env) {
  const expect = await ecpayCheckMac(params, env.ECPAY_HASH_KEY, env.ECPAY_HASH_IV);
  return String(params.CheckMacValue || '').toUpperCase() === expect;
}

/* ---------------- LINE Pay（Request API v3） ---------------- */

const LP_HOST = {
  sandbox: 'https://sandbox-api-pay.line.me',
  production: 'https://api-pay.line.me',
};

export function linepayHost(env) {
  return String(env.LINEPAY_ENV || 'sandbox') === 'production' ? LP_HOST.production : LP_HOST.sandbox;
}

export async function linepayRequest(env, { amount, orderNo, returnUrl, confirmUrl, productName, currency = 'TWD' }) {
  const miss = missingKeys(env, 'linepay');
  if (miss.length) throw new Error(`LINE Pay 缺環境變數：${miss.join(', ')}`);
  const body = {
    amount: Number(amount),
    currency,
    orderId: String(orderNo),
    packages: [{
      id: String(orderNo),
      amount: Number(amount),
      products: [{ name: String(productName || '訂單商品').slice(0, 80), quantity: 1, price: Number(amount) }],
    }],
    redirectUrls: { returnUrl, confirmUrl },
  };
  const nonce = crypto.randomUUID();
  const path = '/v3/payments/request';
  const signature = await linepaySignature(env, path, body, nonce);
  const res = await fetch(linepayHost(env) + path, {
    method: 'POST',
    headers: {
      'content-type': 'application/json',
      'X-LINE-ChannelId': env.LINEPAY_CHANNEL_ID,
      'X-LINE-Authorization-Nonce': nonce,
      'X-LINE-Authorization': signature,
    },
    body: JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok || data.returnCode !== '0000') {
    throw new Error(`LINE Pay request 失敗：${data.returnCode || res.status} ${data.returnMessage || ''}`);
  }
  return data.info || {};
}

export async function linepayConfirm(env, { transactionId, amount }) {
  const path = `/v3/payments/${transactionId}/confirm`;
  const body = { amount: Number(amount), currency: 'TWD' };
  const nonce = crypto.randomUUID();
  const signature = await linepaySignature(env, path, body, nonce);
  const res = await fetch(linepayHost(env) + path, {
    method: 'POST',
    headers: {
      'content-type': 'application/json',
      'X-LINE-ChannelId': env.LINEPAY_CHANNEL_ID,
      'X-LINE-Authorization-Nonce': nonce,
      'X-LINE-Authorization': signature,
    },
    body: JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok || data.returnCode !== '0000') {
    throw new Error(`LINE Pay confirm 失敗：${data.returnCode || res.status} ${data.returnMessage || ''}`);
  }
  return data.info || {};
}

async function linepaySignature(env, path, body, nonce) {
  const text = `${String(env.LINEPAY_CHANNEL_SECRET)}${path}${JSON.stringify(body)}${nonce}`;
  const key = await crypto.subtle.importKey(
    'raw',
    new TextEncoder().encode(String(env.LINEPAY_CHANNEL_SECRET)),
    { name: 'HMAC', hash: 'SHA-256' },
    false,
    ['sign'],
  );
  const sig = await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(text));
  return btoa(String.fromCharCode(...new Uint8Array(sig)));
}
