// 用 CDP 量測首頁：真實視窗寬、水平溢出、動態元件狀態
const http = require("http");

function get(path) {
  return new Promise((res, rej) => {
    http.get({ host: "127.0.0.1", port: 9222, path }, (r) => {
      let d = ""; r.on("data", (c) => (d += c)); r.on("end", () => res(d));
    }).on("error", rej);
  });
}

(async () => {
  const targets = JSON.parse(await get("/json/list"));
  let page = targets.find((t) => t.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let id = 0; const waits = new Map(); const logs = [];
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.id && waits.has(m.id)) { waits.get(m.id)(m); waits.delete(m.id); }
    if (m.method === "Runtime.consoleAPICalled") logs.push(m.params.args.map(a => a.value).join(" "));
    if (m.method === "Runtime.exceptionThrown") logs.push("EXC: " + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text));
  };
  const send = (method, params = {}) => new Promise((r) => { const i = ++id; waits.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  await new Promise((r) => (ws.onopen = r));
  await send("Runtime.enable"); await send("Page.enable");

  const width = Number(process.argv[2] || 1440);
  const evalJS = async (expr) => {
    const r = await send("Runtime.evaluate", { expression: expr, returnByValue: true, awaitPromise: true });
    if (r.result?.exceptionDetails) return "ERR " + JSON.stringify(r.result.exceptionDetails.exception?.description);
    return r.result?.result?.value;
  };

  await send("Emulation.setDeviceMetricsOverride", { width, height: 900, deviceScaleFactor: 1, mobile: width < 700 });
  await send("Page.navigate", { url: "http://127.0.0.1:8099/index.html" });
  await new Promise((r) => setTimeout(r, 3500));

  const report = await evalJS(`(() => {
    const d = document.documentElement;
    const out = {
      innerWidth: window.innerWidth,
      docScrollWidth: d.scrollWidth,
      docClientWidth: d.clientWidth,
      overflowX: d.scrollWidth - d.clientWidth,
      wide: [...document.querySelectorAll('body *')].filter(el => el.getBoundingClientRect().right > d.clientWidth + 1)
              .slice(0,6).map(el => el.tagName + '.' + (el.className||'').toString().split(' ')[0] + ' r=' + Math.round(el.getBoundingClientRect().right)),
      stats: [...document.querySelectorAll('.stat b')].map(b => b.textContent),
      catCardIn: document.querySelectorAll('.cat-card.in').length + '/' + document.querySelectorAll('.cat-card').length,
      dailyTitle: document.getElementById('dailyTitle')?.textContent.slice(0,28),
      cards: document.querySelectorAll('.car-card').length,
      dots: document.querySelectorAll('.car-dots button').length,
      hasSiteData: !!(window.SITE_DATA && window.SITE_DATA.articles),
      htmlJs: d.classList.contains('js')
    };
    // 測輪播下一頁
    const track = document.getElementById('latestCarousel');
    const next = document.querySelector('[data-car="next"]');
    const before = track.scrollLeft;
    next.click();
    out.scrollBefore = before;
    return out;
  })()`);
  await new Promise((r) => setTimeout(r, 900));
  const after = await evalJS(`(() => {
    const t = document.getElementById('latestCarousel');
    const dots=[...document.querySelectorAll('.car-dots button')];
    return { scrollAfter: t.scrollLeft, dotOn: dots.findIndex(b=>b.classList.contains('on')), nextDisabled: document.querySelector('[data-car="next"]').disabled };
  })()`);
  console.log(JSON.stringify({ width, report, after, logs }, null, 2));
  ws.close();
  process.exit(0);
})();
