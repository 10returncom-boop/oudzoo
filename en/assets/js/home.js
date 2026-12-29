/* home.js — Home page dynamic components: hero parallax/keyword carousel/digital scrolling/latest article carousel/Today’s fragrance/category card halo */
(function () {
  "use strict";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.documentElement.classList.add("js");

  /* ---------- Entry animation ---------- */
  function initReveal() {
    var items = document.querySelectorAll("[data-reveal]");
    if (!items.length) return;
    if (reduce || !("IntersectionObserver" in window)) {
      items.forEach(function (el) { el.classList.add("in"); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -12% 0px", threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });
    /* Insurance: If the viewer is not triggered (cache restore, extremely slow device), all will be displayed after 1.8 seconds */
    setTimeout(function () {
      items.forEach(function (el) { el.classList.add("in"); });
    }, 1800);
  }

  /* ---------- Hero Parallax ---------- */
  function initParallax() {
    var hero = document.querySelector(".hero-full");
    var bg = hero && hero.querySelector(".hero-full-bg");
    if (!hero || !bg || reduce) return;
    var ticking = false;
    window.addEventListener("scroll", function () {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () {
        var y = window.scrollY || document.documentElement.scrollTop;
        if (y < 900) bg.style.transform = "scale(1.06) translate3d(0," + (y * 0.12).toFixed(1) + "px,0)";
        ticking = false;
      });
    }, { passive: true });
  }

  /* ---------- Keyword carousel ---------- */
  function initRotator() {
    var el = document.getElementById("rotWord");
    if (!el) return;
    var words = [];
    try { words = JSON.parse(el.getAttribute("data-words") || "[]"); } catch (e) {}
    if (words.length < 2) return;
    var i = 0, paused = false;
    el.addEventListener("mouseenter", function () { paused = true; });
    el.addEventListener("mouseleave", function () { paused = false; });
    setInterval(function () {
      if (paused || document.hidden) return;
      el.classList.add("swap");
      setTimeout(function () {
        i = (i + 1) % words.length;
        var w = words[i];
        el.textContent = w.q;
        el.setAttribute("href", "search.html?q=" + encodeURIComponent(w.q));
        el.classList.remove("swap");
      }, 280);
    }, 2800);
  }

  /* ---------- Latest article carousel ---------- */
  function initCarousel() {
    var track = document.getElementById("latestCarousel");
    var wrap = track && track.closest(".carousel");
    if (!track || !wrap) return;
    var prev = wrap.parentElement.querySelector('[data-car=\"prev\"]');
    var next = wrap.parentElement.querySelector('[data-car=\"next\"]');
    var dotsBox = wrap.querySelector(".car-dots");
    var cards = [].slice.call(track.children);
    if (!cards.length) return;

    function step() {
      var c = cards[0];
      var gap = parseFloat(getComputedStyle(track).columnGap || "16") || 16;
      return c.getBoundingClientRect().width + gap;
    }
    function pages() {
      return Math.max(1, Math.ceil((track.scrollWidth - track.clientWidth) / step()) + 1);
    }
    function go(n) { track.scrollTo({ left: n * step(), behavior: reduce ? "auto" : "smooth" }); }
    function current() { return Math.round(track.scrollLeft / step()); }

    function buildDots() {
      if (!dotsBox) return;
      var n = pages();
      if (dotsBox.children.length === n) return;
      dotsBox.innerHTML = "";
      for (var i = 0; i < n; i++) {
        var b = document.createElement("button");
        b.type = "button";
        b.setAttribute("aria-label", "Page " + (i + 1) + "");
        b.addEventListener("click", function () { go(Number(this.dataset.p)); });
        b.dataset.p = i;
        dotsBox.appendChild(b);
      }
    }
    function sync() {
      buildDots();
      var cur = current();
      if (dotsBox) [].forEach.call(dotsBox.children, function (b, i) { b.classList.toggle("on", i === cur); });
      if (prev) prev.disabled = track.scrollLeft <= 4;
      if (next) next.disabled = track.scrollLeft >= track.scrollWidth - track.clientWidth - 4;
    }
    if (prev) prev.addEventListener("click", function () { go(Math.max(0, current() - 1)); });
    if (next) next.addEventListener("click", function () { go(Math.min(pages() - 1, current() + 1)); });
    track.addEventListener("scroll", function () { requestAnimationFrame(sync); }, { passive: true });
    window.addEventListener("resize", sync);

    /*Auto play: hover/touch/pause when switching to background */
    var hover = false, touched = false;
    wrap.addEventListener("mouseenter", function () { hover = true; });
    wrap.addEventListener("mouseleave", function () { hover = false; });
    wrap.addEventListener("touchstart", function () { touched = true; }, { passive: true });
    if (!reduce) {
      setInterval(function () {
        if (hover || touched || document.hidden) return;
        var max = pages() - 1;
        var n = current() + 1;
        go(n > max ? 0 : n);
      }, 5200);
    }
    sync();
  }

  /* ---------- Today’s Fragrance ---------- */
  function initDaily() {
    var box = document.getElementById("dailyBox");
    if (!box || !window.SITE_DATA) return;
    var arts = (window.SITE_DATA.articles || []).filter(function (a) { return a.s; });
    if (!arts.length) return;
    var title = document.getElementById("dailyTitle");
    var sum = document.getElementById("dailySum");
    var link = document.getElementById("dailyLink");
    var btn = document.getElementById("dailyShuffle");
    var cur = -1;

    function apply(a) {
      title.textContent = a.title;
      sum.textContent = a.s;
      link.href = "articles/" + a.slug + ".html";
      link.textContent = "Read this:" + (a.catName || "Agarwood") + " →";
    }
    function pick(instant) {
      var i = Math.floor(Math.random() * arts.length);
      if (arts.length > 1 && i === cur) i = (i + 1) % arts.length;
      cur = i;
      var a = arts[i];
      if (instant) { apply(a); return; }
      box.classList.add("is-swapping");
      setTimeout(function () { apply(a); box.classList.remove("is-swapping"); }, 200);
    }
    if (btn) btn.addEventListener("click", function () { pick(false); });
    pick(true); /* Pick an article as soon as you enter the station, so that "Today’s Fragrance" is really alive */
  }

  /* ---------- Category Card: Halo Tracing + Slight Tilt ---------- */
  function initCatCards() {
    var cards = document.querySelectorAll(".cat-card");
    if (!cards.length) return;
    // Only perform 3D tracking on devices that actually have a mouse (can hover) to avoid being disturbed by displacement when clicking on a touch device
    if (!(window.matchMedia && window.matchMedia("(hover:hover) and (pointer:fine)").matches)) return;
    cards.forEach(function (card) {
      card.addEventListener("mousemove", function (e) {
        var r = card.getBoundingClientRect();
        var x = e.clientX - r.left, y = e.clientY - r.top;
        card.style.setProperty("--mx", x + "px");
        card.style.setProperty("--my", y + "px");
        if (reduce) return;
        var rx = ((y / r.height) - 0.5) * -4;
        var ry = ((x / r.width) - 0.5) * 4;
        card.style.transform = "perspective(700px) rotateX(" + rx.toFixed(2) + "deg) rotateY(" + ry.toFixed(2) + "deg) translateY(-4px)";
      });
      card.addEventListener("mouseleave", function () { card.style.transform = ""; });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initReveal(); initParallax(); initRotator();
    initCarousel(); initDaily(); initCatCards();
  });
})();
