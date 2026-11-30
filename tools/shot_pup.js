// Screenshot a URL in a fresh page via the logged-in CDP browser (spark8a24).
// Usage: node shot_pup.js <url> <out.png> <w> <h> [scrollY] [waitMs]
const puppeteer = require('/home/whu/workspace/servers/chatgpt-browser/node_modules/puppeteer-core');
const [url, out, w, h, scrollY, waitMs] = process.argv.slice(2);

(async () => {
  const ver = await (await fetch('http://127.0.0.1:9222/json/version')).json();
  const browser = await puppeteer.connect({ browserWSEndpoint: ver.webSocketDebuggerUrl, defaultViewport: null });
  const page = await browser.newPage();
  await page.setViewport({ width: parseInt(w || '1440', 10), height: parseInt(h || '1100', 10), deviceScaleFactor: 1, isMobile: parseInt(w || '1440', 10) < 600 });
  await page.goto(url, { waitUntil: 'networkidle2', timeout: 90000 });
  await page.evaluate(() => document.fonts.ready.then(() => true));
  await new Promise(r => setTimeout(r, parseInt(waitMs || '1800', 10)));
  if (parseInt(scrollY || '0', 10) > 0) {
    await page.evaluate(y => window.scrollTo(0, y), parseInt(scrollY, 10));
    await new Promise(r => setTimeout(r, 600));
  }
  const meta = await page.evaluate(() => JSON.stringify({
    title: document.title, view: document.body.getAttribute('data-view') || '',
    scrollH: document.documentElement.scrollHeight,
    katex: document.querySelectorAll('.katex').length,
    boot: (document.getElementById('boot') || {}).className || ''
  }));
  await page.screenshot({ path: out, captureBeyondViewport: false });
  console.log('META', meta);
  await page.close();
  await browser.disconnect();
})().catch(e => { console.error('FAIL', e.message); process.exit(1); });
