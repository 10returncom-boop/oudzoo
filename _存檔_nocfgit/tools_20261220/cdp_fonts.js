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
 await send("Page.navigate",{url:"http://127.0.0.1:8099/articles/gyrinops-genus.html"});
 await sleep(2500);
 const ev=async e=>(await send("Runtime.evaluate",{expression:e,returnByValue:true,awaitPromise:true})).result?.result?.value;
 const sel=["body","h1",".article p",".article h2",".nav-label",".b-sum",".pill",".toc a",".lead"];
 for(const s of sel){
   console.log(s, "=>", await ev(`(()=>{const el=document.querySelector('${s}'); if(!el) return 'N/A'; const cs=getComputedStyle(el); return cs.fontFamily.split(',')[0]+' | '+cs.fontWeight+' | '+cs.fontSize;})()`));
 }
 console.log("loaded fonts:", await ev("[...document.fonts].map(f=>f.family+':'+f.weight+':'+f.status).join(' / ')"));
 ws.close();process.exit(0);
})();
