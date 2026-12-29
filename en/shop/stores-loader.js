/*!
 * stores-loader.js — supermarket store list loader
 *Purpose: Store data (approximately 4,800 items) will not be stuffed into index.html, but will be loaded into independent JSON on demand.
 * Write directly back to DB.stores.items after loading (the same array object as STORES in the page),
 * The drop-down store for picking up goods from the supermarket will appear automatically. If it fails, you can still enter the store and code manually.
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
      // Notify the page to redraw (if the user has stopped at the step of selecting a store)
      try {
        var ev = new Event('change', { bubbles: true });
        var el = document.getElementById('f_cvsBrand');
        if (el) el.dispatchEvent(ev);
      } catch (e) {}
    })
    .catch(function () {});
})();
