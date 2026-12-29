/* ============================================================
 * ECPay cash flow injection section (automatically inserted into shop/index.html by install-shop-pay.ps1)
 * Position: Immediately after var ORDER_ENDPOINT = ...; (same IIFE scope)
 * Purpose: Override the checkoutStepHtml/submitOrder two function bindings,
 * Let the payment method menu appear in "Step 3", and change to /shop/api/checkout → Green World when sending.
 * Features: Does not rely on any product information, the same segment can be used on all sites; the entire segment can be removed when there is no cash flow.
 * ============================================================ */
var PAY_ENDPOINT = (CONFIG && CONFIG.payEndpoint) || "/shop/api/checkout";
var PAY_LOOKUP = LOOKUP_ENDPOINT;
var PAY_TS_KEY = (CONFIG && CONFIG.turnstileKey) || "";
var PAY_METHODS = [
  { id: "credit", name: "Credit Card", desc: "Online credit card swiping, including 3D verification" },
  { id: "atm", name: "ATM transfer", desc: "Get a virtual account after sending and transfer money to ATM or online banking" },
  { id: "cvs", name: "Supermarket code", desc: "Get the payment code after sending it, and pay at the supermarket multimedia machine" }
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
    return '<label class=\"payopt\" data-pay=\"' + m.id + '\" style=\"' + (m.id === __paySel ? "border-color:#8a6a3b;background:#fbf6ec" : "") + '\">' +
      '<input type=\"radio\" name=\"__paymethod\" value=\"' + m.id + '\"' + (m.id === __paySel ? " checked" : "") + " />" +
      "<span><b>" + m.name + "</b><small>" + m.desc + "</small></span></label>";
  }).join("");
  return '<div class=\"card paycard\" id=\"payCard\"><h3>Payment method</h3>' + rows +
    '<div class=\"paynote\">After sending, it will be redirected to the Green World secure payment page; the amount will be recalculated by the server, and the actual payment will be subject to the payment page. </div>' +
    (PAY_TS_KEY ? '<div id=\"payTs\"></div>' : "") + "</div>";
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

  // Inquiry form (0 yuan for the whole vehicle) maintains the original "send a letter for inquiry" process
  if (t.inquiry || !t.total) return __origSubmitOrder.apply(this, arguments);

  var digital = !!t.digital;
  var cvs = !digital && f.shipMethod === "cvs_pickup";
  var addr = digital ? "Open online (no shipping)"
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
      shipMethodName: digital ? "Online activation (no shipping)" : (cvs ? ("Supermarket pickup (" + (f.cvsBrand || "7-ELEVEN") + ")") : t.method.name)
    },
    coupon: coupon || "",
    note: f.note || "",
    invoiceText: typeof invoiceText === "function" ? invoiceText() : "",
    turnstileToken: (document.querySelector('[name=\"cf-turnstile-response\"]') || {}).value || ""
  };

  var btn = document.getElementById("submitOrder");
  if (btn) { btn.disabled = true; btn.textContent = "Create payment order..."; }

  fetch(PAY_ENDPOINT, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(payload)
  })
    .then(function (r) { return r.json().then(function (j) { return { status: r.status, j: j }; }); })
    .then(function (o) {
      var j = o.j || {};
      if (!j.ok) throw new Error(j.error || ("HTTP " + o.status));
      if (j.inquiry) { if (btn) { btn.disabled = false; btn.textContent = "Order sent"; } toast("Inquiry request sent"); return; }
      if (j.alreadyPaid) { if (btn) { btn.disabled = false; btn.textContent = "Send the order"; } toast("This order has been paid for"); return; }

      putOrder({
        orderNo: j.orderNo,
        createdAt: new Date().toLocaleString("zh-TW"),
        status: "pending",
        statusLabel: "Pending payment",
        inquiry: false,
        items: lines.map(function (l) { return { sku: l.sku, name: l.name, optionLabel: l.optionLabel, qty: l.qty, price: l.price }; }),
        totals: { subtotal: t.subtotal, discount: t.discount, shipping: t.shipping, tax: t.tax, total: j.amount },
        coupon: coupon || "",
        receiver: { name: f.name, phone: f.phone, email: f.email, line: f.line || "" },
        shipMethod: digital ? "digital" : f.shipMethod,
        shipMethodName: digital ? "Online activation (no shipping)" : (cvs ? ("Supermarket pickup (" + (f.cvsBrand || "7-ELEVEN") + ")") : t.method.name),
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
      if (btn) { btn.disabled = false; btn.textContent = "Send order"; }
      toast("Failed to create payment order:" + err.message + "(You can order by email instead)");
    });
};

// When returning from Green World (?pay=order number), automatically synchronize the latest status to D1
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
      if (o.status === "paid") toast("Payment completed, goods have been reserved for you");
      else if (o.status === "await_atm") toast("ATM virtual account: " + (o.payment.vaAccount || "") + ", please transfer within the deadline");
      else if (o.status === "await_cvs") toast("Supermarket payment code: " + (o.payment.paymentNo || "") + ", please go to the supermarket to pay");
      else if (o.status === "failed") toast("Payment not completed:" + (o.payment.rtnMsg || "Transaction failed"));
      else toast("Order status: " + (o.statusLabel || o.status));
      render();
    })
    .catch(function () {});
})();
