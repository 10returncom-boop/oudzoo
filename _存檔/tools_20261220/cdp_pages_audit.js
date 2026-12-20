const http=require("http");
const req=(p,m="PUT")=>new Promise((res,rej)=>{const r=http.request({host:"127.0.0.1",port:9333,path:p,method:m},s=>{let d="";s.on("data",c=>d+=c);s.on("end",()=>res(d));});r.on("error",rej);r.end();});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const t=JSON.parse(await req("/json/new?about:blank"));
 const ws=new WebSocket(t.webSocketDebuggerUrl);let id=0;const wm=new Map();const errs=[];
 ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id&&wm.has(m.id)){wm.get(m.id)(m);wm.delete(m.id);}
  if(m.method==="Runtime.exceptionThrown")errs.push(m.params.exceptionDetails.text+" @"+(m.params.exceptionDetails.url||""));
  if(m.method==="Log.entryAdded"&&m.params.entry.level==="error")errs.push("LOG:"+m.params.entry.text+" "+(m.params.entry.url||""));};
 const send=(m,p={})=>new Promise(r=>{const i=++id;wm.set(i,r);ws.send(JSON.stringify({id:i,method:m,params:p}));});
 await new Promise(r=>ws.onopen=r);
 await send("Runtime.enable");await send("Log.enable");await send("Page.enable");
 await send("Emulation.setDeviceMetricsOverride",{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
 const ev=async e=>(await send("Runtime.evaluate",{expression:e,returnByValue:true,awaitPromise:true})).result?.result?.value;
 for(const u of ["http://127.0.0.1:8099/","http://127.0.0.1:8099/articles/gyrinops-genus.html","http://127.0.0.1:8099/blog/","http://127.0.0.1:8099/shop/","http://127.0.0.1:8099/search.html","http://127.0.0.1:8099/az.html","http://127.0.0.1:8099/category/origin.html","http://127.0.0.1:8099/404.html"]){
   errs.length=0;
   await send("Page.navigate",{url:u+(u.includes("?")?"&":"?")+"cb="+Date.now()}); await sleep(2000);
   const h=await ev("document.querySelectorAll('h1').length");
   const links=await ev("document.querySelectorAll('a[href]').length");
   const broken=await ev("document.querySelectorAll('img').length");
   console.log(u.replace('http://127.0.0.1:8099',''), "h1:",h,"links:",links,"imgs:",broken,"errs:",JSON.stringify(errs.slice(0,3)));
 }
 ws.close();process.exit(0);
})();
