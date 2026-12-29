// 真實寬度截圖（含滾動觸發進場動畫）+ 檢查 reveal
const http = require("http"); const fs = require("fs");
const req = (p, method="PUT") => new Promise((res, rej) => {
  const r = http.request({ host:"127.0.0.1", port:9333, path:p, method }, (s) => { let d=""; s.on("data",c=>d+=c); s.on("end",()=>res(d)); });
  r.on("error", rej); r.end();
});
(async () => {
  const width = Number(process.argv[2] || 1440);
  const out = process.argv[3] || `D:/_____325WWW______21站/Oudzoo_沉香知識百科_20261227_shots/home_v4_${width}.png`;
  const t = JSON.parse(await req("/json/new?about:blank"));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  let id = 0; const waits = new Map(); const errs = [];
  ws.onmessage = (e) => { const m = JSON.parse(e.data);
    if (m.id && waits.has(m.id)) { waits.get(m.id)(m); waits.delete(m.id); }
    if (m.method === "Runtime.exceptionThrown") errs.push(m.params.exceptionDetails.text);
  };
  const send = (method, params={}) => new Promise(r => { const i=++id; waits.set(i,r); ws.send(JSON.stringify({id:i,method,params})); });
  await new Promise(r => (ws.onopen = r));
  await send("Runtime.enable"); await send("Page.enable");
  await send("Emulation.setDeviceMetricsOverride", { width, height: 900, deviceScaleFactor: 1, mobile: width < 700 });
  await send("Page.navigate", { url: "http://127.0.0.1:8099/index.html" });
  await new Promise(r => setTimeout(r, 2600));
  const ev = async (e) => (await send("Runtime.evaluate", { expression: e, returnByValue: true, awaitPromise: true })).result?.result?.value;
  // 分段滾動觸發 IntersectionObserver
  const H = await ev("document.documentElement.scrollHeight");
  for (let y = 0; y < H; y += 600) { await ev(`window.scrollTo(0,${y})`); await new Promise(r => setTimeout(r, 120)); }
  await ev("window.scrollTo(0,0)"); await new Promise(r => setTimeout(r, 900));
  const state = await ev(`({catIn: document.querySelectorAll('.cat-card.in').length, dots: document.querySelectorAll('.car-dots button').length, stat: [...document.querySelectorAll('.stat b')].map(b=>b.textContent).join(',')})`);
  const h = await ev("document.documentElement.scrollHeight");
  const shot = await send("Page.captureScreenshot", { format: "png", captureBeyondViewport: true, clip: { x:0, y:0, width, height: Math.min(h, 4000), scale: 1 } });
  fs.writeFileSync(out, Buffer.from(shot.result.data, "base64"));
  console.log(JSON.stringify({ width, height: h, state, errs, out }));
  ws.close(); process.exit(0);
})();

