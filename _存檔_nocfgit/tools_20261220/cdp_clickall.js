// 逐一點擊：側欄文章連結、mega 選單連結、分類卡，回報是否導航
const http = require("http");
const PORT = 9333;
const req = (p, method = "PUT") => new Promise((res, rej) => {
  const r = http.request({ host: "127.0.0.1", port: PORT, path: p, method }, (s) => { let d = ""; s.on("data", c => d += c); s.on("end", () => res(d)); });
  r.on("error", rej); r.end();
});
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
async function open(width) {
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
  await send("Emulation.setDeviceMetricsOverride", { width, height: 900, deviceScaleFactor: 1, mobile: width < 700 });
  return { ws, send, errs };
}
(async () => {
  const width = Number(process.argv[2] || 1440);
  const tests = [
    { name: "側欄文章連結", sel: ".sidebar li.tree-item ul li a" },
    { name: "側欄分類列", sel: ".sidebar a.tree-row" },
    { name: "mega 文章連結", sel: ".mega-grid li a" },
    { name: "分類卡", sel: ".cat-card" }
  ];
  for (const t of tests) {
    const { ws, send, errs } = await open(width);
    await send("Page.navigate", { url: "http://127.0.0.1:8099/index.html" });
    await sleep(2300);
    const ev = async (e) => (await send("Runtime.evaluate", { expression: e, returnByValue: true, awaitPromise: true })).result?.result?.value;
    // 展開 mega（把滑鼠移上去）以確保可見
    await ev(`(()=>{const n=document.querySelector('.nav-item'); if(n){n.classList.add('open');} const m=document.querySelector('.mega'); if(m){m.style.display='block';m.style.opacity='1';m.style.visibility='visible';}})()`);
    const r = await ev(`(()=>{
      const el=document.querySelector('${t.sel}');
      if(!el) return {err:'not found'};
      const b=el.getBoundingClientRect();
      if(b.width<1||b.height<1) return {err:'zero size', href:el.getAttribute('href')};
      return {href:el.getAttribute('href'), x:b.left+b.width/2, y:b.top+b.height/2, w:Math.round(b.width), h:Math.round(b.height)};
    })()`);
    if (!r || r.err) { console.log(t.name, "→", JSON.stringify(r)); ws.close(); continue; }
    await ev(`(()=>{const el=document.querySelector('${t.sel}'); const y=el.getBoundingClientRect().top+window.scrollY-200; window.scrollTo(0,y);})()`);
    await sleep(700);
    const p = await ev(`(()=>{const el=document.querySelector('${t.sel}');const b=el.getBoundingClientRect();return {x:b.left+b.width/2,y:b.top+b.height/2,}, })()`).catch(() => null);
    const pt = await ev(`(()=>{const el=document.querySelector('${t.sel}');const b=el.getBoundingClientRect();return {x:b.left+b.width/2,y:b.top+b.height/2};})()`);
    await send("Input.dispatchMouseEvent", { type: "mousePressed", x: pt.x, y: pt.y, button: "left", clickCount: 1 });
    await send("Input.dispatchMouseEvent", { type: "mouseReleased", x: pt.x, y: pt.y, button: "left", clickCount: 1 });
    await sleep(1500);
    const after = await ev("location.pathname + location.hash");
    console.log(t.name, "href=", r.href, "→ 目前:", after, after.includes(".html") && after !== "/index.html" ? "✅ 有跳轉" : "❌ 沒跳轉", errs.length ? JSON.stringify(errs) : "");
    ws.close();
  }
  process.exit(0);
})();
