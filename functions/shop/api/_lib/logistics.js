// 第三方物流（綠界物流）介接層
//
// 狀態說明（2026-11-12）：
//   本模組已依綠界物流 CreateShippingOrder 規格把參數、簽章、錯誤處理寫好，
//   但**尚未以真實物流帳號實測**（測試特店未開通物流服務）。因此預設停用：
//   只有 env.ECPAY_LOGISTICS_ENABLED === '1' 時才會真的呼叫 API，
//   否則一律走「人工填單號」模式，並把原因寫進 shipments.error。
//
// 需要的 Secrets：
//   ECPAY_LOGISTICS_ENABLED=1
//   ECPAY_LOGISTICS_MERCHANT_ID（通常同金流特店）
//   ECPAY_LOGISTICS_HASH_KEY / ECPAY_LOGISTICS_HASH_IV
//   ECPAY_LOGISTICS_SENDER_NAME / ECPAY_LOGISTICS_SENDER_PHONE / ECPAY_LOGISTICS_SENDER_ZIP /
//   ECPAY_LOGISTICS_SENDER_ADDRESS（寄件人資料，超商取貨必填）

import { ecpayUrlEncode } from './ecpay.js';
import { md5Hex } from './md5.js';

const ENDPOINTS = {
  create: 'https://logistics.ecpay.com.tw/Express/Create',
  create_home: 'https://logistics.ecpay.com.tw/Express/Create',
  print: 'https://logistics.ecpay.com.tw/helper/printTradeDocument',
};

// 物流 API 的 CheckMacValue 為 MD5（與金流 AioCheckOut 的 SHA-256 不同）
export function makeLogisticsCheckMac(params, hashKey, hashIV) {
  const keys = Object.keys(params)
    .filter((k) => k !== 'CheckMacValue' && params[k] !== undefined && params[k] !== null && params[k] !== '')
    .sort();
  let raw = 'HashKey=' + hashKey;
  for (const k of keys) raw += '&' + k + '=' + params[k];
  raw += '&HashIV=' + hashIV;
  return md5Hex(ecpayUrlEncode(raw).toLowerCase());
}

/** 物流代號：UNIMART(7-11) / FAMI(全家) / HILIFE(萊爾富) / HOME(宅配) */
export const LOGISTICS_TYPES = {
  UNIMART: { label: '7-ELEVEN 取貨', cvs: true },
  FAMI: { label: '全家取貨', cvs: true },
  HILIFE: { label: '萊爾富取貨', cvs: true },
  HOME: { label: '宅配到府', cvs: false },
};

export function logisticsReady(env) {
  return String(env.ECPAY_LOGISTICS_ENABLED || '') === '1'
    && !!env.ECPAY_LOGISTICS_MERCHANT_ID
    && !!env.ECPAY_LOGISTICS_HASH_KEY
    && !!env.ECPAY_LOGISTICS_HASH_IV;
}

/**
 * 建立物流單。
 * 回傳 { mode: 'api'|'manual', ok, trackingNo, logisticsId, error, raw }
 * 呼叫端（admin/ship.js）負責把結果寫進 shipments / orders。
 */
export async function createShippingOrder(env, order) {
  const type = String(order.logistics_type || (order.ship_method === 'cvs_pickup' ? 'UNIMART' : 'HOME')) .toUpperCase();
  const meta = LOGISTICS_TYPES[type] || LOGISTICS_TYPES.HOME;

  if (!logisticsReady(env)) {
    return {
      mode: 'manual',
      ok: true,
      error: '物流 API 未啟用（未設定 ECPAY_LOGISTICS_*），請人工建立物流單後填入單號',
      trackingNo: '',
      logisticsId: '',
    };
  }

  const goodsAmount = Number(order.amount) || 0;
  const receiver = safeObj(order.receiver_json);
  const params = {
    MerchantID: env.ECPAY_LOGISTICS_MERCHANT_ID,
    MerchantTradeNo: String(order.order_no).slice(0, 20),
    MerchantTradeDate: twNow(),
    LogisticsType: meta.cvs ? 'CVS' : 'HOME',
    LogisticsSubType: meta.cvs ? type : (type === 'HOME' ? 'TCAT' : type),
    GoodsAmount: String(goodsAmount),
    GoodsName: '商品一批',
    ReceiverName: String(receiver.name || '').slice(0, 10),
    ReceiverPhone: String(receiver.phone || '').replace(/[^0-9]/g, '').slice(0, 10),
    ReceiverCellPhone: String(receiver.phone || '').replace(/[^0-9]/g, '').slice(0, 10),
    ReceiverEmail: String(receiver.email || '').slice(0, 50),
    ReceiverStoreID: String(order.store_id || '').slice(0, 10),
    ServerReplyURL: `${base(env)}/shop/api/ecpay/logistics-notify`,
    SenderName: env.ECPAY_LOGISTICS_SENDER_NAME || '商店',
    SenderPhone: String(env.ECPAY_LOGISTICS_SENDER_PHONE || '').replace(/[^0-9]/g, '').slice(0, 10),
    SenderZipCode: env.ECPAY_LOGISTICS_SENDER_ZIP || '',
    SenderAddress: env.ECPAY_LOGISTICS_SENDER_ADDRESS || '',
  };
  if (!meta.cvs) {
    params.ReceiverAddress = String(order.address_text || '').replace(/\s+/g, ' ').replace(/^\d{3,5}\s*/, '');
    params.ReceiverZipCode = (String(order.address_text || '').match(/^(\d{3,5})/) || [])[1] || '';
    params.Temperature = '0001';
    params.Distance = '00';
    params.Specification = '0001';
    params.IsCollection = 'N';
  } else if (!params.ReceiverStoreID) {
    return { mode: 'api', ok: false, error: '超商取貨缺門市代號，無法建立物流單', trackingNo: '', logisticsId: '' };
  }

  params.CheckMacValue = makeLogisticsCheckMac(params, env.ECPAY_LOGISTICS_HASH_KEY, env.ECPAY_LOGISTICS_HASH_IV);

  try {
    const body = new URLSearchParams(params).toString();
    const res = await fetch(ENDPOINTS.create, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body,
    });
    const txt = await res.text();
    const j = parseJsonish(txt);
    if (!j || String(j.RtnCode) !== '1') {
      return {
        mode: 'api', ok: false,
        error: '物流 API 回報失敗：' + (j ? `${j.RtnCode} ${j.RtnMsg || ''}` : txt.slice(0, 120)),
        trackingNo: '', logisticsId: '', raw: txt.slice(0, 2000),
      };
    }
    return {
      mode: 'api', ok: true,
      trackingNo: String(j.BookingNote || j.AllPayLogisticsID || ''),
      logisticsId: String(j.AllPayLogisticsID || ''),
      raw: txt.slice(0, 2000),
    };
  } catch (e) {
    return { mode: 'api', ok: false, error: '物流 API 連線失敗：' + (e && e.message || e), trackingNo: '', logisticsId: '' };
  }
}

function safeObj(v) {
  try { return typeof v === 'string' ? JSON.parse(v) : (v || {}); } catch (e) { return {}; }
}

function parseJsonish(txt) {
  try { return JSON.parse(txt); } catch (e) { /* 綠界物流回傳格式可能是 URL-encoded */ }
  try {
    const o = {};
    new URLSearchParams(txt).forEach((v, k) => { o[k] = v; });
    return Object.keys(o).length ? o : null;
  } catch (e) { return null; }
}

function twNow() {
  const d = new Date(Date.now() + 8 * 3600 * 1000);
  const p = (n) => String(n).padStart(2, '0');
  return `${d.getUTCFullYear()}/${p(d.getUTCMonth() + 1)}/${p(d.getUTCDate())} ${p(d.getUTCHours())}:${p(d.getUTCMinutes())}:${p(d.getUTCSeconds())}`;
}

function base(env) {
  return (env.SHOP_BASE_URL || 'https://331.today').replace(/\/+$/, '');
}
