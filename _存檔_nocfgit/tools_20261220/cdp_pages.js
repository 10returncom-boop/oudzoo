// 檢查文章頁是否正常渲染（標題、正文長度、樣式、錯誤）
const http = require("http");
const PORT = 9333;
const req = (p, method = "PUT") => new Promise((res, rej) => {
  const r = http.request({ host: "127.0.0.1", port: PORT, path: p, method }, (s) => { let d = ""; s.on("data", c => d += c); s.on("end", () => res(d)); });
  r.on("error", rej); r.end();
});
(async () => {
  const urls = ["articles/yunnan-agarwood.html", "articles/what-is-agarwood.html", "category/overview.html"];
  for (const u of urls) {
    const t = JSON.parse(await req("/json/new?about:blank"));
    const ws = new WebSocket(t.webSocketDebuggerUrl);
    let id = 0; const waits = new Map();
    ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && waits.has(m.id)) { waits.get(m.id)(m); waits.delete(m.id); } };
    const send = (method, params = {}) => new Promise(r => { const i = ++id; waits.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
    await new Promise(r => (ws.onopen = r));
    await send("Runtime.enable"); await send("Page.enable");
    await send("Emulation.setDeviceMetricsOverride", { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
    await send("Page.navigate", { url: "http://127.0.0.1:8099/" + u });
    await new Promise(r => setTimeout(r, 2200));
    const r = (await send("Runtime.evaluate", { expression: `({
      t: document.title,
      h1: (document.querySelector('h1')||{}).textContent,
      bodyLen: document.body.innerText.length,
      css: !!document.querySelector('link[rel=stylesheet][href*="style.css"]'),
      art: document.querySelectorAll('article, .article-body, .page-card').length,
      firstP: (document.querySelector('.article p, .page-card p, main p')||{}).textContent
    })`, returnByValue: true })).result?.result?.value;
    console.log(u, JSON.stringify(r).slice(0, 400));
    ws.close();
  }
  process.exit(0);
})();
