const http = require("http");
function get(path){return new Promise((res,rej)=>{http.get("http://127.0.0.1:9222"+path,r=>{let d="";r.on("data",c=>d+=c);r.on("end",()=>res(JSON.parse(d)))}).on("error",rej)})}
(async()=>{
  const list=await get("/json/list");
  const page=list.find(t=>t.type==="page"&&t.url.includes("github.com"));
  const ws=new WebSocket(page.webSocketDebuggerUrl);
  let id=0; const p=new Map();
  ws.onmessage=e=>{const m=JSON.parse(e.data); if(m.id&&p.has(m.id)){p.get(m.id)(m.result);p.delete(m.id)}};
  await new Promise(r=>ws.onopen=r);
  const send=(method,params={})=>new Promise(r=>{const i=++id;p.set(i,r);ws.send(JSON.stringify({id:i,method,params}))});
  await send("Runtime.enable");
  const out=await send("Runtime.evaluate",{expression:`JSON.stringify({url:location.href,user:(document.querySelector('meta[name=user-login]')||{}).content||'',title:document.title,text:document.body.innerText.slice(0,300)})`,returnByValue:true});
  console.log(out.result.value);
  ws.close(); process.exit(0);
})().catch(e=>{console.error(e.message);process.exit(1)});
