// 滾到卡片後，在視口內量測命中元素並以真實滑鼠事件點擊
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

  // 滾動讓第一張卡進入視口中央
  await ev(`(()=>{const c=document.querySelector('.lg-card');window.scrollTo(0, c.getBoundingClientRect().top + window.scrollY - 300);})()`);
  await sleep(1200);
  const probe = await ev(`(()=>{
    const c=document.querySelector('.lg-card');
    const r=c.getBoundingClientRect();
    const pts=[[r.left+r.width/2,r.top+30],[r.left+r.width/2,r.top+r.height/2],[r.left+120,r.top+r.height-30]];
    return {rect:{x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height)},
      hits: pts.map(([x,y])=>{const el=document.elementFromPoint(x,y);return el?{tag:el.tagName,cls:String(el.className||''),inCard:c.contains(el)}:null;}),
      pe: getComputedStyle(c).pointerEvents, z: getComputedStyle(c).zIndex};
  })()`);
  console.log("probe:", JSON.stringify(probe));

  const p = await ev(`(()=>{const c=document.querySelector('.lg-card');const r=c.getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+40};})()`);
  await send("Input.dispatchMouseEvent", { type: "mouseMoved", x: p.x, y: p.y });
  await sleep(300);
  await send("Input.dispatchMouseEvent", { type: "mousePressed", x: p.x, y: p.y, button: "left", clickCount: 1 });
  await send("Input.dispatchMouseEvent", { type: "mouseReleased", x: p.x, y: p.y, button: "left", clickCount: 1 });
  await sleep(1600);
  console.log("url after click:", await ev("location.href"));
  ws.close(); process.exit(0);
})();
