// 局部截圖：滾到指定選擇器後，截視口畫面
// 用法：node cdp_section.js <width> <selector> <outPath>
const http = require("http"); const fs = require("fs");
const PORT = 9333;
const req = (p, method = "PUT") => new Promise((res, rej) => {
  const r = http.request({ host: "127.0.0.1", port: PORT, path: p, method }, (s) => { let d = ""; s.on("data", c => d += c); s.on("end", () => res(d)); });
  r.on("error", rej); r.end();
});
(async () => {
  const width = Number(process.argv[2] || 390);
  const sel = process.argv[3] || "#latest";
  const out = process.argv[4] || `D:/_____325WWW______21站/Oudzoo_沉香知識百科_20261227_shots/section_${width}.png`;
  const t = JSON.parse(await req("/json/new?about:blank"));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  let id = 0; const waits = new Map();
  ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && waits.has(m.id)) { waits.get(m.id)(m); waits.delete(m.id); } };
  const send = (method, params = {}) => new Promise(r => { const i = ++id; waits.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  await new Promise(r => (ws.onopen = r));
  await send("Runtime.enable"); await send("Page.enable");
  await send("Emulation.setDeviceMetricsOverride", { width, height: 1000, deviceScaleFactor: 1, mobile: width < 700 });
  await send("Page.navigate", { url: "http://127.0.0.1:8099/index.html" });
  await new Promise(r => setTimeout(r, 2600));
  const ev = async (e) => (await send("Runtime.evaluate", { expression: e, returnByValue: true, awaitPromise: true })).result?.result?.value;
  await ev(`document.querySelector('${sel}').scrollIntoView({block:'start'})`);
  await new Promise(r => setTimeout(r, 1200));
  const shot = await send("Page.captureScreenshot", { format: "png" });
  fs.writeFileSync(out, Buffer.from(shot.result.data, "base64"));
  console.log(JSON.stringify({ width, out }));
  ws.close(); process.exit(0);
})();
