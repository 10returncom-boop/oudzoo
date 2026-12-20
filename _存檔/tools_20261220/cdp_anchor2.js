const http=require("http");
const req=(p,m="PUT")=>new Promise((res,rej)=>{const r=http.request({host:"127.0.0.1",port:9222,path:p,method:m},s=>{let d="";s.on("data",c=>d+=c);s.on("end",()=>res(d));});r.on("error",rej);r.end();});
(async()=>{
 const t=JSON.parse(await req("/json/new?about:blank"));
 const ws=new WebSocket(t.webSocketDebuggerUrl); let id=0; const w=new Map();
 ws.onmessage=e=>{const m=JSON.parse(e.data); if(m.id&&w.has(m.id)){w.get(m.id)(m);w.delete(m.id);}};
 const send=(me,pa={})=>new Promise(r=>{const i=++id;w.set(i,r);ws.send(JSON.stringify({id:i,method:me,params:pa}));});
 await new Promise(r=>ws.onopen=r);
 await send("Runtime.enable");await send("Page.enable");
 await send("Emulation.setDeviceMetricsOverride",{width:1440,height:900,deviceScaleFactor:1,mobile:false});
 await send("Page.navigate",{url:"http://127.0.0.1:8099/index.html"}); await new Promise(r=>setTimeout(r,2500));
 const ev=async e=>(await send("Runtime.evaluate",{expression:e,returnByValue:true,awaitPromise:true})).result?.result?.value;
 await ev(`document.querySelector('a[href="#latest"]').click()`); await new Promise(r=>setTimeout(r,3000));
 const pos=await ev(`Math.round(document.getElementById('latest').getBoundingClientRect().top)`);
 const auto=await ev(`new Promise(res=>{const t=document.getElementById('latestCarousel');const a=t.scrollLeft;setTimeout(()=>res(a+'->'+t.scrollLeft),6500);})`);
 console.log(JSON.stringify({anchorTop:pos, autoplay:auto}));
 ws.close();process.exit(0);
})();
