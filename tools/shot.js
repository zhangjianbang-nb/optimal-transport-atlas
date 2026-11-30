#!/usr/bin/env node
/* CDP screenshot helper: node shot.js <url> <out> <w> <h> [scrollY] [waitMs] */
const fs = require("fs");
const http = require("http");

const url = process.argv[2];
const out = process.argv[3];
const W = parseInt(process.argv[4] || "1440", 10);
const H = parseInt(process.argv[5] || "1100", 10);
const scrollY = parseInt(process.argv[6] || "0", 10);
const waitMs = parseInt(process.argv[7] || "1400", 10);

function get(path) {
  return new Promise((resolve, reject) => {
    http.get("http://127.0.0.1:9333" + path, (res) => {
      let d = "";
      res.on("data", (c) => (d += c));
      res.on("end", () => resolve(JSON.parse(d)));
    }).on("error", reject);
  });
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  let list;
  for (let i = 0; i < 30; i++) {
    try { list = await get("/json/list"); break; } catch (e) { await sleep(200); }
  }
  if (!list) throw new Error("no CDP targets");
  const page = list.find((t) => t.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  let id = 0;
  const pending = new Map();
  const errors = [];
  ws.onmessage = (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) {
      const { resolve, reject } = pending.get(msg.id);
      pending.delete(msg.id);
      if (msg.error) reject(new Error(JSON.stringify(msg.error))); else resolve(msg.result);
    } else if (msg.method === "Runtime.exceptionThrown") {
      errors.push(msg.params.exceptionDetails.text + " " + (msg.params.exceptionDetails.exception?.description || ""));
    } else if (msg.method === "Log.entryAdded" && msg.params.entry.level === "error") {
      errors.push(msg.params.entry.text);
    }
  };
  function send(method, params) {
    return new Promise((resolve, reject) => {
      const mid = ++id;
      pending.set(mid, { resolve, reject });
      ws.send(JSON.stringify({ id: mid, method, params: params || {} }));
    });
  }
  await new Promise((r) => (ws.onopen = r));
  await send("Runtime.enable");
  await send("Log.enable");
  await send("Page.enable");
  await send("Network.enable");
  await send("Network.setCacheDisabled", { cacheDisabled: true });
  await send("Emulation.setDeviceMetricsOverride", { width: W, height: H, deviceScaleFactor: 1, mobile: W < 600 });
  const loaded = new Promise((resolve) => {
    const h = (ev) => {
      const m = JSON.parse(ev.data);
      if (m.method === "Page.loadEventFired") { ws.removeEventListener("message", h); resolve(); }
    };
    ws.addEventListener("message", h);
  });
  await send("Page.navigate", { url });
  await Promise.race([loaded, sleep(8000)]);
  await send("Runtime.evaluate", { expression: "document.fonts.ready.then(()=>true)", awaitPromise: true });
  await sleep(waitMs);
  if (scrollY > 0) {
    await send("Runtime.evaluate", { expression: "window.scrollTo(0," + scrollY + ")" });
    await sleep(500);
  }
  const meta = await send("Runtime.evaluate", {
    expression: "JSON.stringify({title:document.title,boot:(document.getElementById('boot')||{}).className,opacity:document.getElementById('boot')?getComputedStyle(document.getElementById('boot')).opacity:'',scrollH:document.documentElement.scrollHeight,view:(document.body.getAttribute('data-view')||''),katex:document.querySelectorAll('.katex').length,inner:innerWidth,y:Math.round(scrollY),toc:(document.getElementById('mobileToc')||{}).className||'',css:(document.querySelector('link[href*='site.css']')||{}).href||''})",
    returnByValue: true
  });
  const shot = await send("Page.captureScreenshot", { format: "png", fromSurface: true, captureBeyondViewport: false });
  fs.writeFileSync(out, Buffer.from(shot.data, "base64"));
  console.log("META", meta.result.value);
  if (errors.length) console.log("ERRORS", JSON.stringify(errors.slice(0, 8)));
  else console.log("ERRORS none");
  ws.close();
  process.exit(0);
})().catch((e) => { console.error("FAIL", e.message); process.exit(1); });
