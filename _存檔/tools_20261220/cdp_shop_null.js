const http=require("http");
const req=(p,m="PUT")=>new Promise((res,rej)=>{const r=http.request({host:"127.0.0.1",port:9333,path:p,method:m},s=>{let d="";s.on("data",c=>d+=c);s.on("end",()=>res(d));});r.on("error",rej);r.end();});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const t=JSON.parse(await req("/json/new?about:blank"));
 const ws=new WebSocket(t.webSocketDebuggerUrl);let id=0;const wm=new Map();
 ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id&&wm.has(m.id)){wm.get(m.id)(m);wm.delete(m.id);}};
 const send=(m,p={})=>new Promise(r=>{const i=++id;wm.set(i,r);ws.send(JSON.stringify({id:i,method:m,params:p}));});
 await new Promise(r=>ws.onopen=r);
 await send("Runtime.enable");await send("Page.enable");
 await send("Emulation.setDeviceMetricsOverride",{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
 await send("Page.navigate",{url:"http://127.0.0.1:8099/shop/"}); await sleep(2200);
 const ev=async e=>(await send("Runtime.evaluate",{expression:e,returnByValue:true,awaitPromise:true})).result?.result?.value;
 console.log("img src 含 null:", await ev("[...document.querySelectorAll('img')].map(i=>i.getAttribute('src')).join(' | ')"));
 console.log("link href 含 null:", await ev("[...document.querySelectorAll('link')].map(i=>i.getAttribute('href')).filter(h=>/null/.test(h||'')).join(' | ')"));
 console.log("任何 null 屬性:", await ev("(()=>{const out=[];document.querySelectorAll('*').forEach(el=>{['src','href','data-src','style'].forEach(a=>{const v=el.getAttribute&&el.getAttribute(a);if(v&&/null/.test(v))out.push(el.tagName+'['+a+']='+v.slice(0,80));});});return out.slice(0,8).join(' ; ');})()"));
 ws.close();process.exit(0);
})();
