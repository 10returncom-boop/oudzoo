/*!
 * stores-loader.js — 超商門市清單載入器
 * 目的：門市資料（約 4,800 筆）不塞進 index.html，改成獨立 JSON 按需載入，
 *       載入後直接寫回 DB.stores.items（與頁面內 STORES 是同一個陣列物件），
 *       超商取貨的門市下拉就會自動出現，失敗時仍可手動輸入門市與代號。
 */
(function () {
  'use strict';
  if (!window.DB || !DB.stores) return;
  if (!Array.isArray(DB.stores.items)) DB.stores.items = [];
  if (DB.stores.items.length) return;
  if (window.__storesLoading) return;
  window.__storesLoading = true;

  var url = '/shop/stores.json';
  fetch(url, { cache: 'force-cache' })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (j) {
      if (!j || !Array.isArray(j.items)) return;
      var items = DB.stores.items;
      for (var i = 0; i < j.items.length; i++) items.push(j.items[i]);
      DB.stores.updated = j.updated || '';
      DB.stores.source = j.source || '';
      // 通知頁面重繪（若使用者已經停在選門市那一步）
      try {
        var ev = new Event('change', { bubbles: true });
        var el = document.getElementById('f_cvsBrand');
        if (el) el.dispatchEvent(ev);
      } catch (e) {}
    })
    .catch(function () {});
})();
