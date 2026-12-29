// 點擊診斷：找出卡片中心的實際元素，並模擬真實滑鼠點擊
// 用法：node cdp_click.js <width>
const http = require("http");
const PORT = 9333;
const req = (p, method = "PUT") => new Promise((res, rej) => {
  const r = http.request({ host: "127.0.0.1", port: PORT, path: p, method }, (s) => { let d = ""; s.on("data", c => d += c); s.on("end", () => res(d)); });
  r.on("error", rej); r.end();
});
(async () => {
  const width = Number(process.argv[2] || 1440);
  const t = JSON.parse(await req("/json/new?about:blank"));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  let id = 0; const waits = new Map(); const errs = [];
  ws.onmessage = (e) => { const m = JSON.parse(e.data);
    if (m.id && waits.has(m.id)) { waits.get(m.id)(m); waits.delete(m.id); }
    if (m.method === "Runtime.exceptionThrown") errs.push(m.params.exceptionDetails.text);
  };
  const send = (method, params = {}) => new Promise(r => { const i = ++id; waits.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  await new Promise(r => (ws.onopen = r));
  await send("Runtime.enable"); await send("Page.enable");
  await send("Emulation.setDeviceMetricsOverride", { width, height: 1000, deviceScaleFactor: 1, mobile: width < 700 });
  await send("Page.navigate", { url: "http://127.0.0.1:8099/index.html" });
  await new Promise(r => setTimeout(r, 2600));
  const ev = async (e) => (await send("Runtime.evaluate", { expression: e, returnByValue: true, awaitPromise: true })).result?.result?.value;

  // 1) 卡片資訊
  const info = await ev(`(() => {
    const c = document.querySelector('.lg-card');
    if (!c) return {err:'no lg-card'};
    c.scrollIntoView({block:'center'});
    const r = c.getBoundingClientRect();
    const mid = document.elementFromPoint(r.left + r.width/2, r.top + 40);
    return { href: c.getAttribute('href'), rect: {x:Math.round(r.x), y:Math.round(r.y), w:Math.round(r.width), h:Math.round(r.height)},
             topEl: mid ? mid.tagName + '.' + (mid.className||'') : null,
             insideCard: c.contains(mid) };
  })()`);
  console.log("card:", JSON.stringify(info));

  await new Promise(r => setTimeout(r, 600));
  // 2) 真實滑鼠事件點擊
  const rect = await ev(`(() => { const c=document.querySelector('.lg-card'); const r=c.getBoundingClientRect(); return {x:r.left+r.width/2, y:r.top+40}; })()`);
  await send("Input.dispatchMouseEvent", { type: "mousePressed", x: rect.x, y: rect.y, button: "left", clickCount: 1 });
  await send("Input.dispatchMouseEvent", { type: "mouseReleased", x: rect.x, y: rect.y, button: "left", clickCount: 1 });
  await new Promise(r => setTimeout(r, 1800));
  console.log("after click url:", await ev("location.href"));
  console.log("errs:", JSON.stringify(errs));
  ws.close(); process.exit(0);
})();
