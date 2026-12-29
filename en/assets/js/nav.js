/* nav.js — Tree-like sidebar expansion/collapse + mobile hamburger menu */
(function () {
  document.addEventListener("DOMContentLoaded", function () {
    // Sidebar tree navigation
    const tree = document.querySelector(".sidebar .tree");
    if (tree) {
      tree.querySelectorAll(".tree-row").forEach(function (row) {
        row.addEventListener("click", function (e) {
          const li = row.parentElement;
          if (!li.querySelector(":scope > ul")) return; // No sublist: go to the link as usual
          const onTwisty = e.target.closest(".twisty");
          // Arrow or non-link column (group name) → only expand/collapse; click the category name itself → go to the category page
          if (onTwisty || row.tagName !== "A") { e.preventDefault(); li.classList.toggle("open"); }
        });
      });
      const cur = tree.querySelector("a.current");
      if (cur) {
        let p = cur.parentElement;
        while (p && p !== tree) {
          if (p.classList && p.classList.contains("tree-item")) p.classList.add("open");
          p = p.parentElement;
        }
      }
    }

    // Mobile hamburger menu: copy the top navigation into the drawer
    const hamburger = document.querySelector(".hamburger");
    const drawer = document.querySelector(".drawer");
    if (hamburger && drawer) {
      const nav = document.querySelector(".main-nav");
      if (nav) drawer.querySelector(".drawer-inner").innerHTML = nav.outerHTML;
      const backdrop = document.createElement("div");
      backdrop.className = "drawer-backdrop";
      document.body.appendChild(backdrop);
      function close() { drawer.classList.remove("open"); backdrop.classList.remove("open"); }
      hamburger.addEventListener("click", function () { drawer.classList.toggle("open"); backdrop.classList.toggle("open"); });
      backdrop.addEventListener("click", close);
      document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
    }

    //Top navigation: click to fix the drop-down (click or click outside/Esc to close to avoid running away after removing the mouse)
    const topItems = document.querySelectorAll(".main-nav .nav-item");
    if (topItems.length) {
      topItems.forEach(function (item) {
        const label = item.querySelector(":scope > .nav-label");
        if (!label) return;
        label.addEventListener("click", function (e) {
          const wasOpen = item.classList.contains("open");
          topItems.forEach(function (it) { it.classList.remove("open"); });
          if (!wasOpen) item.classList.add("open");
          e.stopPropagation();
        });
      });
      document.addEventListener("click", function (e) {
        if (!e.target.closest(".main-nav .nav-item")) {
          topItems.forEach(function (it) { it.classList.remove("open"); });
        }
      });
      document.addEventListener("keydown", function (e) {
        if (e.key === "Escape") topItems.forEach(function (it) { it.classList.remove("open"); });
      });
    }
  });
})();
