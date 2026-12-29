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
 const ev=async e=>(await send("Runtime.evaluate",{expression:e,returnByValue:true,awaitPromise:true})).result?.result?.value;
 for(const u of ["http://127.0.0.1:8099/articles/gyrinops-genus.html","http://127.0.0.1:8099/blog/","http://127.0.0.1:8099/index.html"]){
   await send("Page.navigate",{url:u}); await sleep(2200);
   console.log("==",u);
   for(const s of ["h1","h2",".article p","main .lead",".nav-label",".b-sum",".pill",".toc a"]){
     const v=await ev(`(()=>{const el=document.querySelector('${s}'); if(!el) return '-'; const cs=getComputedStyle(el); return cs.fontFamily.split(',')[0].replace(/"/g,'')+' '+cs.fontWeight;})()`);
     if(v!=='-') console.log("  ",s,"=>",v);
   }
 }
 ws.close();process.exit(0);
})();
