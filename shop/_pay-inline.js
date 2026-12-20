/* ============================================================
 * ECPay 金流注入段（由 install-shop-pay.ps1 自動插入 shop/index.html）
 * 位置：緊接在 var ORDER_ENDPOINT = ...; 之後（同一個 IIFE 作用域）
 * 目的：覆寫 checkoutStepHtml / submitOrder 兩個函式綁定，
 *       讓「第 3 步」出現付款方式選單，送出時改走 /shop/api/checkout → 綠界。
 * 特性：不依賴任何商品資料，所有站台可用同一段；沒接金流時可整段移除。
 * ============================================================ */
var PAY_ENDPOINT = (CONFIG && CONFIG.payEndpoint) || "/shop/api/checkout";
var PAY_LOOKUP = LOOKUP_ENDPOINT;
var PAY_TS_KEY = (CONFIG && CONFIG.turnstileKey) || "";
var PAY_METHODS = [
  { id: "credit", name: "信用卡", desc: "線上刷卡，含 3D 驗證" },
  { id: "atm", name: "ATM 轉帳", desc: "送出後取得虛擬帳號，至 ATM 或網路銀行轉帳" },
  { id: "cvs", name: "超商代碼", desc: "送出後取得繳費代碼，至超商多媒體機台繳費" }
];
var __paySel = (function () {
  try { return localStorage.getItem("__sk_pay_method") || "credit"; } catch (e) { return "credit"; }
})();
function __paySet(id) {
  __paySel = id;
  try { localStorage.setItem("__sk_pay_method", id); } catch (e) {}
}
function __payStyle() {
  if (document.getElementById("__paycss")) return;
  var st = document.createElement("style");
  st.id = "__paycss";
  st.textContent =
    ".paycard{margin-top:18px}.paycard h3{margin:0 0 10px;font-size:15px}" +
    ".payopt{display:flex;gap:10px;align-items:flex-start;border:1px solid #e2d7c5;border-radius:12px;padding:10px 12px;margin-bottom:8px;cursor:pointer;background:#fff}" +
    ".payopt.on{border-color:#8a6a3b;background:#fbf6ec}.payopt input{margin-top:3px}" +
    ".payopt b{display:block;font-size:14px}.payopt small{font-size:12px;color:#6b5a44}" +
    ".paynote{font-size:12px;color:#6b5a44;margin-top:6px}";
  document.head.appendChild(st);
}
function __payCardHtml() {
  var rows = PAY_METHODS.map(function (m) {
    return '<label class="payopt" data-pay="' + m.id + '" style="' + (m.id === __paySel ? "border-color:#8a6a3b;background:#fbf6ec" : "") + '">' +
      '<input type="radio" name="__paymethod" value="' + m.id + '"' + (m.id === __paySel ? " checked" : "") + " />" +
      "<span><b>" + m.name + "</b><small>" + m.desc + "</small></span></label>";
  }).join("");
  return '<div class="card paycard" id="payCard"><h3>付款方式</h3>' + rows +
    '<div class="paynote">送出後會轉導到綠界安全付款頁；金額由伺服器重新計算，實際應付以付款頁為準。</div>' +
    (PAY_TS_KEY ? '<div id="payTs"></div>' : "") + "</div>";
}
var __origCheckoutStepHtml = checkoutStepHtml;
checkoutStepHtml = function () {
  var html = __origCheckoutStepHtml.apply(this, arguments);
  if (state.step !== 3 || String(html).indexOf("payCard") >= 0) return html;
  __payStyle();
  return html + __payCardHtml();
};
document.addEventListener("change", function (e) {
  if (e.target && e.target.name === "__paymethod") __paySet(e.target.value);
});
document.addEventListener("click", function (e) {
  var lab = e.target && e.target.closest ? e.target.closest("[data-pay]") : null;
  if (!lab) return;
  __paySet(lab.getAttribute("data-pay"));
  document.querySelectorAll("[data-pay]").forEach(function (el) {
    var on = el.getAttribute("data-pay") === __paySel;
    el.style.borderColor = on ? "#8a6a3b" : "#e2d7c5";
    el.style.background = on ? "#fbf6ec" : "#fff";
    var r = el.querySelector("input");
    if (r) r.checked = on;
  });
});

var __origSubmitOrder = submitOrder;
submitOrder = function () {
  var f = state.form;
  for (var s = 1; s <= 2; s++) {
    if (!validateStep(s)) { state.step = s; render(); return; }
  }
  var lines = cartLines();
  if (!lines.length) return;
  var t = computeTotals(lines, coupon, f.shipMethod, f.county, f.district);

  // 詢價單（整車 0 元）維持原本「寄信詢價」流程
  if (t.inquiry || !t.total) return __origSubmitOrder.apply(this, arguments);

  var digital = !!t.digital;
  var cvs = !digital && f.shipMethod === "cvs_pickup";
  var addr = digital ? "線上開通（不寄送）"
    : cvs ? ((f.cvsBrand || "7-ELEVEN") + " " + f.county + f.district + "｜" + f.storeName + "（" + f.storeId + "）")
    : ((f.zip || "") + " " + f.county + f.district + " " + (f.address || "")).trim();

  var payload = {
    orderNo: newOrderNo(),
    paymentMethod: __paySel,
    items: lines.map(function (l) { return { sku: l.sku, qty: l.qty, optionLabel: l.optionLabel }; }),
    receiver: { name: f.name, phone: f.phone, email: f.email, line: f.line || "" },
    ship: {
      method: digital ? "digital" : f.shipMethod,
      county: f.county || "", district: f.district || "", zip: f.zip || "",
      address: f.address || "", cvsBrand: f.cvsBrand || "",
      storeName: f.storeName || "", storeId: f.storeId || "",
      addressText: addr,
      shipMethodName: digital ? "線上開通（不寄送）" : (cvs ? ("超商取貨（" + (f.cvsBrand || "7-ELEVEN") + "）") : t.method.name)
    },
    coupon: coupon || "",
    note: f.note || "",
    invoiceText: typeof invoiceText === "function" ? invoiceText() : "",
    turnstileToken: (document.querySelector('[name="cf-turnstile-response"]') || {}).value || ""
  };

  var btn = document.getElementById("submitOrder");
  if (btn) { btn.disabled = true; btn.textContent = "建立付款單…"; }

  fetch(PAY_ENDPOINT, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(payload)
  })
    .then(function (r) { return r.json().then(function (j) { return { status: r.status, j: j }; }); })
    .then(function (o) {
      var j = o.j || {};
      if (!j.ok) throw new Error(j.error || ("HTTP " + o.status));
      if (j.inquiry) { if (btn) { btn.disabled = false; btn.textContent = "送出訂單"; } toast("已送出詢價需求"); return; }
      if (j.alreadyPaid) { if (btn) { btn.disabled = false; btn.textContent = "送出訂單"; } toast("此訂單已完成付款"); return; }

      putOrder({
        orderNo: j.orderNo,
        createdAt: new Date().toLocaleString("zh-TW"),
        status: "pending",
        statusLabel: "待付款",
        inquiry: false,
        items: lines.map(function (l) { return { sku: l.sku, name: l.name, optionLabel: l.optionLabel, qty: l.qty, price: l.price }; }),
        totals: { subtotal: t.subtotal, discount: t.discount, shipping: t.shipping, tax: t.tax, total: j.amount },
        coupon: coupon || "",
        receiver: { name: f.name, phone: f.phone, email: f.email, line: f.line || "" },
        shipMethod: digital ? "digital" : f.shipMethod,
        shipMethodName: digital ? "線上開通（不寄送）" : (cvs ? ("超商取貨（" + (f.cvsBrand || "7-ELEVEN") + "）") : t.method.name),
        addressText: addr,
        storeName: f.storeName || "", storeId: f.storeId || "",
        paymentMethod: __paySel, paid: false
      });

      var form = document.createElement("form");
      form.method = "POST";
      form.action = j.action;
      form.style.display = "none";
      Object.keys(j.params || {}).forEach(function (k) {
        var i = document.createElement("input");
        i.type = "hidden"; i.name = k; i.value = j.params[k];
        form.appendChild(i);
      });
      document.body.appendChild(form);
      form.submit();
    })
    .catch(function (err) {
      if (btn) { btn.disabled = false; btn.textContent = "送出訂單"; }
      toast("建立付款單失敗：" + err.message + "（可改用 Email 訂購）");
    });
};

// 由綠界返回（?pay=訂單編號）時，自動向 D1 同步最新狀態
(function () {
  var m = /[?&]pay=([^&]+)/.exec(location.search);
  if (!m) return;
  var no = decodeURIComponent(m[1]).toUpperCase();
  var list = orders();
  var rec = null;
  for (var i = 0; i < list.length; i++) if (String(list[i].orderNo).toUpperCase() === no) { rec = list[i]; break; }
  if (!rec || !rec.receiver || !rec.receiver.email) return;
  fetch(PAY_LOOKUP + "/" + encodeURIComponent(no) + "?email=" + encodeURIComponent(rec.receiver.email))
    .then(function (r) { return r.json(); })
    .then(function (j) {
      if (!j.ok) return;
      var o = j.order;
      rec.status = o.status; rec.statusLabel = o.statusLabel;
      rec.totals = o.totals; rec.shipping = o.shipping || rec.shipping;
      if (o.payment) rec.payment = o.payment;
      putOrder(rec);
      if (o.status === "paid") toast("付款完成，已為您保留商品");
      else if (o.status === "await_atm") toast("ATM 虛擬帳號：" + (o.payment.vaAccount || "") + "，請於期限內轉帳");
      else if (o.status === "await_cvs") toast("超商繳費代碼：" + (o.payment.paymentNo || "") + "，請至超商繳費");
      else if (o.status === "failed") toast("付款未完成：" + (o.payment.rtnMsg || "交易失敗"));
      else toast("訂單狀態：" + (o.statusLabel || o.status));
      render();
    })
    .catch(function () {});
})();
