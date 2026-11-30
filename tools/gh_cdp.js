const http = require("http");
const fs = require("fs");
function get(path){return new Promise((res,rej)=>{http.get("http://127.0.0.1:9222"+path,r=>{let d="";r.on("data",c=>d+=c);r.on("end",()=>res(JSON.parse(d)))}).on("error",rej)})}
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
  const url=process.argv[2];
  const expr=process.argv[3]||"document.body.innerText.slice(0,1000)";
  const list=await get("/json/list");
  const page=list.find(t=>t.type==="page"&&t.url.includes("github.com"));
  const ws=new WebSocket(page.webSocketDebuggerUrl);
  let id=0; const p=new Map();
  ws.onmessage=e=>{const m=JSON.parse(e.data); if(m.id&&p.has(m.id)){p.get(m.id)(m.result);p.delete(m.id)}};
  await new Promise(r=>ws.onopen=r);
  const send=(method,params={})=>new Promise(r=>{const i=++id;p.set(i,r);ws.send(JSON.stringify({id:i,method,params}))});
  await send("Runtime.enable"); await send("Page.enable");
  if(url){await send("Page.navigate",{url}); await sleep(3500);}
  const out=await send("Runtime.evaluate",{expression:expr,returnByValue:true,awaitPromise:true});
  console.log(JSON.stringify(out.result.value));
  ws.close(); process.exit(0);
})().catch(e=>{console.error(e.message);process.exit(1)});
