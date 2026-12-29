const http=require("http");
const req=(p,m="PUT")=>new Promise((res,rej)=>{const r=http.request({host:"127.0.0.1",port:9333,path:p,method:m},s=>{let d="";s.on("data",c=>d+=c);s.on("end",()=>res(d));});r.on("error",rej);r.end();});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const [url,w,h]=[process.argv[2],parseInt(process.argv[3]||"1440"),parseInt(process.argv[4]||"1000")];
(async()=>{
 const t=JSON.parse(await req("/json/new?about:blank"));
 const ws=new WebSocket(t.webSocketDebuggerUrl);let id=0;const wm=new Map();
 ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id&&wm.has(m.id)){wm.get(m.id)(m);wm.delete(m.id);}};
 const send=(method,params={})=>new Promise(r=>{const i=++id;wm.set(i,r);ws.send(JSON.stringify({id:i,method,params}));});
 await new Promise(r=>ws.onopen=r);
 await send("Runtime.enable");await send("Page.enable");
 await send("Emulation.setDeviceMetricsOverride",{width:w,height:h,deviceScaleFactor:1,mobile:false});
 await send("Page.navigate",{url});
 await sleep(2500);
 const ev=async e=>(await send("Runtime.evaluate",{expression:e,returnByValue:true,awaitPromise:true})).result?.result?.value;
 const out=await ev(`(()=>{
   const art=document.querySelector('.article'); if(!art) return 'no .article';
   const nodes=[...art.children];
   const rects=nodes.map(n=>{const r=n.getBoundingClientRect();return {tag:n.tagName.toLowerCase(),cls:n.className||'',top:r.top+scrollY,bottom:r.bottom+scrollY,h:r.height,txt:(n.textContent||'').trim().slice(0,18)};});
   const gaps=[];
   for(let i=1;i<rects.length;i++){const g=rects[i].top-rects[i-1].bottom; if(g>28) gaps.push({gap:Math.round(g),after:rects[i-1].tag+'.'+rects[i-1].cls+' 「'+rects[i-1].txt+'」',before:rects[i].tag+'.'+rects[i].cls+' 「'+rects[i].txt+'」'});}
   // 空元素
   const empties=[...art.querySelectorAll('p,div,section,span')].filter(n=>!(n.textContent||'').trim() && !n.querySelector('img,svg,video')).map(n=>n.tagName.toLowerCase()+'.'+(n.className||'')+' h='+Math.round(n.getBoundingClientRect().height));
   // 段落樣式
   const p=art.querySelector('p'); const cs=p?getComputedStyle(p):null;
   const h2=art.querySelector('h2'); const cs2=h2?getComputedStyle(h2):null;
   return JSON.stringify({total:rects.length, gaps:gaps.slice(0,12), empties:empties.slice(0,10),
     pStyle:cs?{mt:cs.marginTop,mb:cs.marginBottom,lh:cs.lineHeight,fs:cs.fontSize}:null,
     h2Style:cs2?{mt:cs2.marginTop,mb:cs2.marginBottom}:null},null,1);
 })()`);
 console.log(out);
 ws.close();process.exit(0);
})();
