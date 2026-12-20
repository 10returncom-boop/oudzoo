// 乾淨測試：分類卡 / 側欄列 的命中元素（不強制顯示 mega）
const http = require("http");
const PORT = 9333;
const req = (p, method = "PUT") => new Promise((res, rej) => {
  const r = http.request({ host: "127.0.0.1", port: PORT, path: p, method }, (s) => { let d = ""; s.on("data", c => d += c); s.on("end", () => res(d)); });
  r.on("error", rej); r.end();
});
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
(async () => {
  const width = Number(process.argv[2] || 1440);
  const t = JSON.parse(await req("/json/new?about:blank"));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  let id = 0; const waits = new Map();
  ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && waits.has(m.id)) { waits.get(m.id)(m); waits.delete(m.id); } };
  const send = (method, params = {}) => new Promise(r => { const i = ++id; waits.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  await new Promise(r => (ws.onopen = r));
  await send("Runtime.enable"); await send("Page.enable");
  await send("Emulation.setDeviceMetricsOverride", { width, height: 900, deviceScaleFactor: 1, mobile: width < 700 });
  await send("Page.navigate", { url: "http://127.0.0.1:8099/index.html" });
  await sleep(2400);
  const ev = async (e) => (await send("Runtime.evaluate", { expression: e, returnByValue: true, awaitPromise: true })).result?.result?.value;

  for (const sel of [".cat-card", ".sidebar a.tree-row"]) {
    const probe = await ev(`(()=>{
      const el = document.querySelector('${sel}');
      if(!el) return {err:'not found'};
      window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY - 260);
      const b = el.getBoundingClientRect();
      const x = b.left + b.width/2, y = b.top + b.height/2;
      const hit = document.elementFromPoint(x, y);
      return {href: el.getAttribute('href'), box:{x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height)},
              hit: hit ? {tag:hit.tagName, cls:String(hit.className||''), id:hit.id} : null,
              inEl: hit ? el.contains(hit) : false,
              stack: (document.elementsFromPoint(x,y)||[]).slice(0,4).map(e=>e.tagName+'.'+(e.className||''))};
    })()`);
    console.log(sel, JSON.stringify(probe));
    if (probe && probe.box) {
      const p = await ev(`(()=>{const b=document.querySelector('${sel}').getBoundingClientRect();return {x:b.left+b.width/2,y:b.top+b.height/2};})()`);
      await send("Input.dispatchMouseEvent", { type: "mousePressed", x: p.x, y: p.y, button: "left", clickCount: 1 });
      await send("Input.dispatchMouseEvent", { type: "mouseReleased", x: p.x, y: p.y, button: "left", clickCount: 1 });
      await sleep(1400);
      console.log("  → 點擊後位置:", await ev("location.pathname"));
    }
  }
  ws.close(); process.exit(0);
})();
