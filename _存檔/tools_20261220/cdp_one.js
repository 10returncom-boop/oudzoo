const http=require("http");
const req=(p,m="PUT")=>new Promise((res,rej)=>{const r=http.request({host:"127.0.0.1",port:9222,path:p,method:m},s=>{let d="";s.on("data",c=>d+=c);s.on("end",()=>res(d));});r.on("error",rej);r.end();});
(async()=>{
 const url=process.argv[2];
 const t=JSON.parse(await req("/json/new?about:blank"));
 const ws=new WebSocket(t.webSocketDebuggerUrl); let id=0; const w=new Map();
 ws.onmessage=e=>{const m=JSON.parse(e.data); if(m.id&&w.has(m.id)){w.get(m.id)(m);w.delete(m.id);}};
 const send=(me,pa={})=>new Promise(r=>{const i=++id;w.set(i,r);ws.send(JSON.stringify({id:i,method:me,params:pa}));});
 await new Promise(r=>ws.onopen=r);
 await send("Runtime.enable");await send("Page.enable");await send("Network.enable");
 await send("Network.setCacheDisabled",{cacheDisabled:true});
 await send("Emulation.setDeviceMetricsOverride",{width:390,height:900,deviceScaleFactor:1,mobile:true});
 await send("Page.navigate",{url}); await new Promise(r=>setTimeout(r,2500));
 const ev=async e=>(await send("Runtime.evaluate",{expression:e,returnByValue:true})).result?.result?.value;
 console.log(url, JSON.stringify(await ev(`({inner:innerWidth, scroll:document.documentElement.scrollWidth, layoutW:Math.round(document.querySelector('.layout').getBoundingClientRect().width), parent:document.querySelector('.layout').parentElement.tagName+'.'+document.querySelector('.layout').parentElement.className, parentDisplay:getComputedStyle(document.querySelector('.layout').parentElement).display, parentW:Math.round(document.querySelector('.layout').parentElement.getBoundingClientRect().width)})`)));
 ws.close();process.exit(0);
})();
