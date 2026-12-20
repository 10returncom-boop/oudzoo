const http=require("http");
const req=(p,m="PUT")=>new Promise((res,rej)=>{const r=http.request({host:"127.0.0.1",port:9333,path:p,method:m},s=>{let d="";s.on("data",c=>d+=c);s.on("end",()=>res(d));});r.on("error",rej);r.end();});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const [url]=[process.argv[2]];
(async()=>{
 const t=JSON.parse(await req("/json/new?about:blank"));
 const ws=new WebSocket(t.webSocketDebuggerUrl);let id=0;const wm=new Map();
 ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id&&wm.has(m.id)){wm.get(m.id)(m);wm.delete(m.id);}};
 const send=(method,params={})=>new Promise(r=>{const i=++id;wm.set(i,r);ws.send(JSON.stringify({id:i,method,params}));});
 await new Promise(r=>ws.onopen=r);
 await send("Runtime.enable");await send("Page.enable");
 await send("Emulation.setDeviceMetricsOverride",{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
 await send("Page.navigate",{url});
 await sleep(2500);
 const ev=async e=>(await send("Runtime.evaluate",{expression:e,returnByValue:true,awaitPromise:true})).result?.result?.value;
 console.log(await ev(`(()=>{
   const art=document.querySelector('.article');
   const kids=[...art.children].slice(0,6).map(n=>{const r=n.getBoundingClientRect();const cs=getComputedStyle(n);return n.tagName.toLowerCase()+'.'+(n.className||'')+' top='+Math.round(r.top+scrollY)+' h='+Math.round(r.height)+' disp='+cs.display+' mt='+cs.marginTop+' mb='+cs.marginBottom;});
   const artR=art.getBoundingClientRect();
   return 'article top='+Math.round(artR.top+scrollY)+' pad='+getComputedStyle(art).paddingTop+'\\n'+kids.join('\\n');
 })()`));
 ws.close();process.exit(0);
})();
