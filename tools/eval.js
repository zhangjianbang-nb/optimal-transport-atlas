#!/usr/bin/env node
/* CDP evaluate helper: node eval.js <url> <expr> [waitMs] */
const http = require("http");
const url = process.argv[2];
const expr = process.argv[3] || "document.body.innerText.slice(0,800)";
const waitMs = parseInt(process.argv[4] || "1600", 10);
const W = parseInt(process.argv[5] || "1440", 10);
const H = parseInt(process.argv[6] || "1100", 10);
function get(path) {
  return new Promise((resolve, reject) => {
    http.get("http://127.0.0.1:9333" + path, (res) => {
      let d = ""; res.on("data", c => d += c);
      res.on("end", () => resolve(JSON.parse(d)));
    }).on("error", reject);
  });
}
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const list = await get("/json/list");
  const page = list.find(t => t.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let id = 0; const p = new Map();
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && p.has(m.id)) { p.get(m.id)(m.result); p.delete(m.id); } };
  await new Promise(r => ws.onopen = r);
  const send = (method, params = {}) => new Promise(r => { const i = ++id; p.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  await send("Runtime.enable"); await send("Page.enable"); await send("Network.enable"); await send("Network.setCacheDisabled", { cacheDisabled: true });
  await send("Emulation.setDeviceMetricsOverride", { width: W, height: H, deviceScaleFactor: 1, mobile: W < 600 });
  await send("Page.navigate", { url }); await sleep(waitMs);
  const out = await send("Runtime.evaluate", { expression: expr, returnByValue: true, awaitPromise: true });
  console.log(JSON.stringify(out.result.value));
  ws.close(); process.exit(0);
})().catch(e => { console.error(e.message); process.exit(1); });
