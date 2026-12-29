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
 await send("Page.navigate",{url:"http://127.0.0.1:8099/shop/"}); await sleep(2200);
 const ev=async e=>(await send("Runtime.evaluate",{expression:e,returnByValue:true,awaitPromise:true})).result?.result?.value;
 console.log(await ev("(()=>{const i=[...document.querySelectorAll('img')].find(x=>x.getAttribute('src')==='null'); if(!i) return 'none'; let p=i, chain=[]; for(let k=0;k<4&&p;k++,p=p.parentElement) chain.push(p.tagName+'.'+p.className); return chain.join(' < ') + ' || 附近文字: ' + (i.parentElement.textContent||'').trim().slice(0,60);})()"));
 ws.close();process.exit(0);
})();
