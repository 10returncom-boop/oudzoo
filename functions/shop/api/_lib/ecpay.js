// 綠界 ECPay 全方位金流（AioCheckOut V5）共用邏輯
// 只放在伺服器端（Pages Functions）執行，HashKey / HashIV 永不外流到前端。
//
// 環境變數（Cloudflare Pages 專案 → Settings → Variables and Secrets）：
//   ECPAY_MERCHANT_ID   特店代號（測試環境為 2000132）
//   ECPAY_HASH_KEY      測試：5294y06JbISpM5x9（正式請用自家後台金鑰）
//   ECPAY_HASH_IV       測試：v77hoKGq4kWxNNIS
//   ECPAY_ENV           test（預設）或 production
//   SHOP_BASE_URL       站台網址，預設 https://331.today
//   SHOP_DB             D1 資料庫綁定（訂單表）

const STAGE_ACTION = 'https://payment-stage.ecpay.com.tw/Cashier/AioCheckOut/V5';
const PROD_ACTION = 'https://payment.ecpay.com.tw/Cashier/AioCheckOut/V5';

export function ecpayAction(env) {
  return String((env && env.ECPAY_ENV) || 'test').toLowerCase() === 'production' ? PROD_ACTION : STAGE_ACTION;
}

export function baseUrl(env, request) {
  const fixed = env && env.SHOP_BASE_URL;
  if (fixed) return String(fixed).replace(/\/+$/, '');
  const u = new URL(request.url);
  return u.origin;
}

/**
 * 綠界要求的「.NET Encoding (ecpay)」等價編碼。
 * 與 PHP urlencode 不同：`! * ( )` 必須維持原字元（不得變成 %21 %2A %28 %29），
 * 而 `'` 與 `~` 必須編碼；空白轉 `+`。
 * 參考：https://developers.ecpay.com.tw/?p=38243（URLENCODE CONVERSION TABLE）
 */
export function ecpayUrlEncode(input) {
  return encodeURIComponent(String(input))
    .replace(/%20/g, '+')
    .replace(/~/g, '%7E')
    .replace(/'/g, '%27');
}

async function sha256Hex(text) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return Array.from(new Uint8Array(buf))
    .map((b) => b.toString(16).padStart(2, '0'))
    .join('');
}

/**
 * 綠界 CheckMacValue：
 * 參數（排除 CheckMacValue）依 key 排序 → HashKey=k1=v1&...&HashIV
 * → ECPay 版 URL 編碼整串 → 轉小寫 → SHA-256 → 轉大寫
 * （EncryptType=1 用 SHA-256；未帶 EncryptType 的舊 API 才是 MD5）
 */
export async function makeCheckMacValue(params, hashKey, hashIV) {
  const keys = Object.keys(params)
    .filter((k) => k !== 'CheckMacValue' && params[k] !== undefined && params[k] !== null)
    .sort();
  let raw = 'HashKey=' + hashKey;
  for (const k of keys) raw += '&' + k + '=' + params[k];
  raw += '&HashIV=' + hashIV;
  const encoded = ecpayUrlEncode(raw).toLowerCase();
  return (await sha256Hex(encoded)).toUpperCase();
}

function timingSafeEqual(a, b) {
  const x = String(a || '');
  const y = String(b || '');
  if (x.length !== y.length) return false;
  let diff = 0;
  for (let i = 0; i < x.length; i++) diff |= x.charCodeAt(i) ^ y.charCodeAt(i);
  return diff === 0;
}

/** 驗證綠界回傳的 CheckMacValue（大小寫不拘） */
export async function verifyCheckMacValue(params, hashKey, hashIV) {
  const got = String(params.CheckMacValue || '').toUpperCase();
  if (!got) return false;
  const expect = await makeCheckMacValue(params, hashKey, hashIV);
  return timingSafeEqual(expect, got);
}

/** 台灣時間字串：yyyy/MM/dd HH:mm:ss（綠界 MerchantTradeDate 格式） */
export function twDateTime(date = new Date()) {
  const d = new Date(date.getTime() + 8 * 60 * 60 * 1000);
  const p = (n) => String(n).padStart(2, '0');
  return (
    d.getUTCFullYear() + '/' + p(d.getUTCMonth() + 1) + '/' + p(d.getUTCDate()) +
    ' ' + p(d.getUTCHours()) + ':' + p(d.getUTCMinutes()) + ':' + p(d.getUTCSeconds())
  );
}

/** 綠界欄位不接受的特殊字元先清掉，避免簽章對不上或交易被退 */
function clean(value, max) {
  const s = String(value == null ? '' : value)
    .replace(/[&<>"'`\\]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
  return max ? s.slice(0, max) : s;
}

/**
 * 組 AioCheckOut 參數（尚未簽章）
 * @param {object} o
 * @param {string} o.merchantId
 * @param {string} o.merchantTradeNo  20 碼內英數
 * @param {number} o.totalAmount      整數，新台幣
 * @param {string} o.itemName         商品名稱，多項以 # 分隔
 * @param {string} o.tradeDesc
 * @param {string} o.returnUrl        伺服器端 NotifyURL（必填）
 * @param {string} o.clientBackUrl    消費者付款完成後瀏覽器返回
 * @param {string} o.paymentInfoUrl   ATM／超商取號通知（可與 returnUrl 相同）
 * @param {string} o.choosePayment    ALL / Credit / ATM / CVS
 */
export function buildCheckoutParams(o) {
  const params = {
    MerchantID: String(o.merchantId),
    MerchantTradeNo: String(o.merchantTradeNo).slice(0, 20),
    MerchantTradeDate: twDateTime(),
    PaymentType: 'aio',
    TotalAmount: String(Math.round(Number(o.totalAmount))),
    TradeDesc: clean(o.tradeDesc, 200),
    ItemName: clean(o.itemName, 200),
    ReturnURL: o.returnUrl,
    ChoosePayment: o.choosePayment || 'ALL',
    EncryptType: '1',
  };
  if (o.clientBackUrl) params.ClientBackURL = o.clientBackUrl;
  if (o.paymentInfoUrl) params.PaymentInfoURL = o.paymentInfoUrl;
  if (o.remark) params.Remark = clean(o.remark, 100);
  if (o.customField1) params.CustomField1 = clean(o.customField1, 20);
  return params;
}

/** 商品明細字串：名稱 x 數量，以 # 分隔 */
export function buildItemName(items) {
  return items
    .map((it) => clean(it.name, 60) + ' x' + Number(it.qty || 0))
    .join('#')
    .slice(0, 200);
}
