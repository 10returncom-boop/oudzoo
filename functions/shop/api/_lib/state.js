// 訂單狀態機：狀態只能透過合法流程變更，避免任意寫入造成帳務錯亂。

export const ORDER_STATUSES = {
  pending: '待付款',
  await_atm: '已取號，待 ATM 轉帳',
  await_cvs: '已取號，待超商繳費',
  paid: '已付款',
  shipped: '已出貨',
  delivered: '已送達',
  cancelled: '已取消',
  refunded: '已退款',
  failed: '付款失敗',
  inquiry: '待報價',
};

// from → 允許前往的狀態
const TRANSITIONS = {
  pending: ['await_atm', 'await_cvs', 'paid', 'failed', 'cancelled'],
  await_atm: ['paid', 'failed', 'cancelled'],
  await_cvs: ['paid', 'failed', 'cancelled'],
  paid: ['shipped', 'delivered', 'refunded', 'cancelled'],
  shipped: ['delivered', 'refunded', 'cancelled'],
  delivered: ['refunded'],
  failed: ['pending', 'cancelled', 'paid'],
  inquiry: ['pending', 'cancelled'],
  cancelled: [],
  refunded: [],
};

export function canTransition(from, to) {
  if (from === to) return true;
  const allowed = TRANSITIONS[from];
  if (!allowed) return false;
  return allowed.includes(to);
}

export function assertTransition(from, to) {
  if (!canTransition(from, to)) {
    throw new Error(`訂單狀態不可由 ${from} 變更為 ${to}`);
  }
  return true;
}

/* -------- 物流狀態機（與訂單狀態分開記）-------- */

export const SHIP_STATUSES = {
  none: '未安排',
  pending_pickup: '待出貨',
  label_created: '已建立物流單',
  in_transit: '物流運送中',
  delivered: '已送達',
  returned: '退貨',
  exception: '異常',
};

const SHIP_TRANSITIONS = {
  none: ['pending_pickup', 'label_created'],
  pending_pickup: ['label_created', 'exception', 'returned'],
  label_created: ['in_transit', 'exception', 'returned'],
  in_transit: ['delivered', 'exception', 'returned'],
  delivered: ['returned'],
  returned: [],
  exception: ['label_created', 'in_transit', 'returned', 'pending_pickup'],
};

export function canShipTransition(from, to) {
  if (from === to) return true;
  const allowed = SHIP_TRANSITIONS[from || 'none'];
  if (!allowed) return false;
  return allowed.includes(to);
}

export function assertShipTransition(from, to) {
  if (!canShipTransition(from, to)) {
    throw new Error(`物流狀態不可由 ${from || 'none'} 變更為 ${to}`);
  }
  return true;
}
