// 導覽回歸：側欄名稱 / 側欄箭頭 / 分類卡 / 文章卡
const http = require("http");
const PORT = 9333;
const req = (p, m = "PUT") => new Promise((res, rej) => {
  const r = http.request({ host: "127.0.0.1", port: PORT, path: p, method: m }, (s) => { let d = ""; s.on("data", c => d += c); s.on("end", () => res(d)); });
  r.on("error", rej); r.end();
});
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
(async () => {
  const width = Number(process.argv[2] || 1440);
  async function fresh() {
    const t = JSON.parse(await req("/json/new?about:blank"));
    const ws = new WebSocket(t.webSocketDebuggerUrl);
    let id = 0; const waits = new Map(); const errs = [];
    ws.onmessage = e => { const m = JSON.parse(e.data);
      if (m.id && waits.has(m.id)) { waits.get(m.id)(m); waits.delete(m.id); }
      if (m.method === "Runtime.exceptionThrown") errs.push(m.params.exceptionDetails.text);
    };
    const send = (method, params = {}) => new Promise(r => { const i = ++id; waits.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
    await new Promise(r => (ws.onopen = r));
    await send("Runtime.enable"); await send("Page.enable");
    await send("Emulation.setDeviceMetricsOverride", { width, height: 900, deviceScaleFactor: 1, mobile: width < 700 });
    await send("Page.navigate", { url: "http://127.0.0.1:8099/index.html" });
    await sleep(2400);
    const ev = async (e) => (await send("Runtime.evaluate", { expression: e, returnByValue: true, awaitPromise: true })).result?.result?.value;
    await ev("document.documentElement.style.scrollBehavior='auto'");
    return { ws, send, ev, errs };
  }
  const click = async (env, sel, dx = 0.5, dy = 0.5, scrollPad = 240) => {
    await env.ev(`(()=>{const el=document.querySelector('${sel}'); const r=el.getBoundingClientRect(); window.scrollTo(0, r.top+window.scrollY-${scrollPad});})()`);
    await sleep(700);
    const p = await env.ev(`(()=>{const el=document.querySelector('${sel}');const b=el.getBoundingClientRect();return{x:b.left+b.width*${dx},y:b.top+b.height*${dy},hit:(document.elementFromPoint(b.left+b.width*${dx},b.top+b.height*${dy})||{}).className};})()`);
    await env.send("Input.dispatchMouseEvent", { type: "mouseMoved", x: p.x, y: p.y });
    await sleep(150);
    await env.send("Input.dispatchMouseEvent", { type: "mousePressed", x: p.x, y: p.y, button: "left", clickCount: 1 });
    await env.send("Input.dispatchMouseEvent", { type: "mouseReleased", x: p.x, y: p.y, button: "left", clickCount: 1 });
    await sleep(1500);
    return { hit: p.hit, path: await env.ev("location.pathname") };
  };

  // 1) 側欄分類名稱（文字區域，靠右）
  let e = await fresh();
  let r = await click(e, ".sidebar a.tree-row", 0.6, 0.5);
  console.log("側欄分類名稱 →", JSON.stringify(r), r.path.includes("category/") ? "✅" : "❌", e.errs.length ? e.errs : "");
  e.ws.close();

  // 2) 側欄箭頭（點 twisty，靠左）
  e = await fresh();
  const before = await e.ev(`document.querySelector('.sidebar li.tree-item').classList.contains('open')`);
  await e.ev(`(()=>{const el=document.querySelector('.sidebar .tree-item .twisty');const b=el.getBoundingClientRect();return 0;})()`);
  const tw = await e.ev(`(()=>{const el=document.querySelector('.sidebar .tree-item .twisty');const b=el.getBoundingClientRect();return{x:b.left+b.width/2,y:b.top+b.height/2};})()`);
  await e.send("Input.dispatchMouseEvent", { type: "mousePressed", x: tw.x, y: tw.y, button: "left", clickCount: 1 });
  await e.send("Input.dispatchMouseEvent", { type: "mouseReleased", x: tw.x, y: tw.y, button: "left", clickCount: 1 });
  await sleep(700);
  const after = await e.ev(`document.querySelector('.sidebar li.tree-item').classList.contains('open')`);
  const path2 = await e.ev("location.pathname");
  console.log("側欄箭頭 → open:", before, "→", after, path2 === "/index.html" ? "✅ 只切換未跳頁" : "⚠️ 跳頁 " + path2);
  e.ws.close();

  // 3) 分類卡
  e = await fresh();
  r = await click(e, ".cat-card", 0.5, 0.4, 200);
  console.log("分類卡 →", JSON.stringify(r), r.path.includes("category/") ? "✅" : "❌");
  e.ws.close();

  // 4) 文章卡
  e = await fresh();
  r = await click(e, ".lg-card", 0.5, 0.3, 200);
  console.log("文章卡 →", JSON.stringify(r), r.path.includes("articles/") ? "✅" : "❌");
  e.ws.close();
  process.exit(0);
})();
