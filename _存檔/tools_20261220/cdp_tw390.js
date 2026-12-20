const http=require("http");
const req=(p,m="PUT")=>new Promise((res,rej)=>{const r=http.request({host:"127.0.0.1",port:9333,path:p,method:m},s=>{let d="";s.on("data",c=>d+=c);s.on("end",()=>res(d));});r.on("error",rej);r.end();});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const t=JSON.parse(await req("/json/new?about:blank"));
 const ws=new WebSocket(t.webSocketDebuggerUrl);let id=0;const w=new Map();
 ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id&&w.has(m.id)){w.get(m.id)(m);w.delete(m.id);}};
 const send=(method,params={})=>new Promise(r=>{const i=++id;w.set(i,r);ws.send(JSON.stringify({id:i,method,params}));});
 await new Promise(r=>ws.onopen=r);
 await send("Runtime.enable");await send("Page.enable");
 await send("Emulation.setDeviceMetricsOverride",{width:390,height:900,deviceScaleFactor:1,mobile:true});
 await send("Emulation.setTouchEmulationEnabled",{enabled:true});
 await send("Page.navigate",{url:"http://127.0.0.1:8099/index.html"});
 await sleep(2500);
 const ev=async e=>(await send("Runtime.evaluate",{expression:e,returnByValue:true,awaitPromise:true})).result?.result?.value;
 await ev("document.documentElement.style.scrollBehavior='auto'");
 // 先滾到側欄
 await ev("(()=>{const el=document.querySelector('.sidebar .tree-item .twisty');const b=el.getBoundingClientRect();window.scrollTo(0,b.top+window.scrollY-300);})()");
 await sleep(800);
 const before=await ev("document.querySelector('.sidebar li.tree-item').classList.contains('open')");
 const p=await ev("(()=>{const el=document.querySelector('.sidebar .tree-item .twisty');const b=el.getBoundingClientRect();const x=b.left+b.width/2,y=b.top+b.height/2;const h=document.elementFromPoint(x,y);return{x,y,cls:h?(h.className||h.tagName):null};})()");
 console.log("twisty point:",JSON.stringify(p));
 await send("Input.dispatchMouseEvent",{type:"mousePressed",x:p.x,y:p.y,button:"left",clickCount:1});
 await send("Input.dispatchMouseEvent",{type:"mouseReleased",x:p.x,y:p.y,button:"left",clickCount:1});
 await sleep(800);
 console.log("open:",before,"→",await ev("document.querySelector('.sidebar li.tree-item').classList.contains('open')"),"path:",await ev("location.pathname"));
 ws.close();process.exit(0);
})();
