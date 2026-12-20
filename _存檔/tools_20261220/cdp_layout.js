const http = require("http");
const req = (p, method="PUT") => new Promise((res, rej) => {
  const r = http.request({ host:"127.0.0.1", port:9222, path:p, method }, s => { let d=""; s.on("data",c=>d+=c); s.on("end",()=>res(d)); });
  r.on("error", rej); r.end();
});
(async () => {
  const width = Number(process.argv[2] || 390);
  const t = JSON.parse(await req("/json/new?about:blank"));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  let id=0; const waits=new Map();
  ws.onmessage = e => { const m=JSON.parse(e.data); if(m.id&&waits.has(m.id)){waits.get(m.id)(m);waits.delete(m.id);} };
  const send=(method,params={})=>new Promise(r=>{const i=++id;waits.set(i,r);ws.send(JSON.stringify({id:i,method,params}));});
  await new Promise(r=>ws.onopen=r);
  await send("Runtime.enable"); await send("Page.enable"); await send("Network.enable");
  await send("Network.setCacheDisabled",{cacheDisabled:true});
  await send("Emulation.setDeviceMetricsOverride",{width,height:900,deviceScaleFactor:1,mobile:true});
  await send("Page.navigate",{url:"http://127.0.0.1:8099/index.html?nocache="+Date.now()});
  await new Promise(r=>setTimeout(r,3000));
  const ev = async e => (await send("Runtime.evaluate",{expression:e,returnByValue:true})).result?.result?.value;
  const r = await ev(`(() => {
    const L=document.querySelector('.layout');
    const cs=getComputedStyle(L);
    const vp=document.querySelector('meta[name=viewport]');
    const wideEls=[...document.querySelectorAll('body *')].filter(el=>el.getBoundingClientRect().width>document.documentElement.clientWidth+2)
      .map(el=>el.tagName+'.'+(el.className||'').toString().split(' ').slice(0,2).join('.')+' w='+Math.round(el.getBoundingClientRect().width));
    return {
      viewportMeta: vp&&vp.content, innerWidth, outerWidth, dpr: devicePixelRatio,
      layoutClass: L.className, gridCols: cs.gridTemplateColumns, display: cs.display,
      docClient: document.documentElement.clientWidth, bodyW: document.body.getBoundingClientRect().width,
      wideEls: wideEls.slice(0,10)
    };
  })()`);
  console.log(JSON.stringify(r,null,2));
  ws.close(); process.exit(0);
})();
