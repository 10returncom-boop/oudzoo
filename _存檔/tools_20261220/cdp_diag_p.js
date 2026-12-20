// 診斷：確認 CDP 真的在 index.html 上評估，並觀察腳本是否執行
const http = require("http");
const get = (p) => new Promise((res, rej) => {
  const req = http.request({ host: "127.0.0.1", port: 9333, path: p, method: "PUT" }, (r) => {
    let d = ""; r.on("data", c => (d += c)); r.on("end", () => res(d));
  });
  req.on("error", rej); req.end();
});

(async () => {
  const t = JSON.parse(await get("/json/new?http://127.0.0.1:8099/index.html"));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  let id = 0; const waits = new Map(); const logs = [];
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.id && waits.has(m.id)) { waits.get(m.id)(m); waits.delete(m.id); }
    if (m.method === "Runtime.exceptionThrown") logs.push("EXC: " + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text));
  };
  const send = (method, params={}) => new Promise(r => { const i=++id; waits.set(i,r); ws.send(JSON.stringify({id:i,method,params})); });
  await new Promise(r => (ws.onopen = r));
  await send("Runtime.enable"); await send("Page.enable"); await send("Network.enable");
  const width = Number(process.argv[2] || 1440);
  await send("Emulation.setDeviceMetricsOverride", { width, height: 900, deviceScaleFactor: 1, mobile: width < 700 });

  const ev = async (expr) => {
    const r = await send("Runtime.evaluate", { expression: expr, returnByValue: true, awaitPromise: true });
    return r.result?.result?.value ?? ("ERR:" + JSON.stringify(r.result?.exceptionDetails || r.error));
  };

  for (let i = 0; i < 20; i++) {
    await new Promise(r => setTimeout(r, 500));
    const st = await ev("document.readyState + '|' + location.pathname + '|' + document.scripts.length");
    if (st && st.startsWith("complete")) break;
  }

  const info = await ev(`(() => {
    const d = document.documentElement;
    const wide = [...document.querySelectorAll('body *')]
      .filter(el => el.getBoundingClientRect().right > d.clientWidth + 1)
      .map(el => el.tagName + '.' + (el.className||'').toString().split(' ')[0])
      .filter((v,i,a) => a.indexOf(v) === i).slice(0,8);
    return {
      url: location.href, ready: document.readyState,
      innerWidth: innerWidth, scrollWidth: d.scrollWidth, clientWidth: d.clientWidth,
      overflowX: d.scrollWidth - d.clientWidth,
      htmlJs: d.classList.contains('js'),
      hasSiteData: !!(window.SITE_DATA && window.SITE_DATA.articles),
      homeLoaded: typeof document.querySelectorAll('.car-dots button').length,
      dots: document.querySelectorAll('.car-dots button').length,
      catIn: document.querySelectorAll('.cat-card.in').length + '/' + document.querySelectorAll('.cat-card').length,
      stats: [...document.querySelectorAll('.stat b')].map(b=>b.textContent).join(','),
      daily: (document.getElementById('dailyTitle')||{}).textContent?.slice(0,24),
      wide,
      sidebar: !!document.querySelector('.sidebar'),
      crumb: (document.querySelector('.breadcrumb')||{}).textContent
    };
  })()`);
  console.log(JSON.stringify({ width, info, logs }, null, 2));
  ws.close(); process.exit(0);
})();

