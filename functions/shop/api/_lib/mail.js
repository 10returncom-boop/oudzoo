// 通知信：出貨通知（含物流單號與查詢連結）
// 使用 Resend API，未設定 RESEND_API_KEY 時只寫入事件記錄，不影響主流程。

export async function sendShippedMail(env, order, ship) {
  const to = receiverEmail(order);
  const base = (env.SHOP_BASE_URL || 'https://331.today').replace(/\/+$/, '');
  const link = `${base}/shop/?pay=${encodeURIComponent(order.order_no)}`;
  const subject = `【已出貨】訂單 ${order.order_no}`;
  const html = `
  <div style="font-family:'Noto Sans TC',sans-serif;color:#2c2116;line-height:1.7">
    <h2 style="font-size:16px;margin:0 0 12px">您的訂單已出貨</h2>
    <p>訂單編號：<b>${order.order_no}</b></p>
    <p>物流方式：${order.ship_method_name || ''}</p>
    <p>物流單號：<b>${ship.trackingNo || '（由物流商提供後補）'}</b></p>
    <p>查詢訂單與物流狀態：<a href="${link}">${link}</a></p>
    <p style="color:#6b5a44;font-size:12px;margin-top:20px">此信由系統自動寄出，請勿直接回覆。</p>
  </div>`;

  if (!env.RESEND_API_KEY || !to) {
    return { sent: false, reason: env.RESEND_API_KEY ? 'no-receiver-email' : 'RESEND_API_KEY 未設定' };
  }

  try {
    const res = await fetch('https://api.resend.com/emails', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${env.RESEND_API_KEY}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        from: env.ORDER_FROM || 'noreply@331.today',
        to: [to],
        subject,
        html,
      }),
    });
    const ok = res.ok;
    return { sent: ok, reason: ok ? '' : `HTTP ${res.status}` };
  } catch (e) {
    return { sent: false, reason: String(e && e.message || e) };
  }
}

function receiverEmail(order) {
  try {
    const r = typeof order.receiver_json === 'string' ? JSON.parse(order.receiver_json) : (order.receiver || {});
    return String(r.email || '').trim();
  } catch (e) {
    return '';
  }
}
