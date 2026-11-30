// Enable GitHub Pages (main / root) via the logged-in CDP browser.
// Usage: node pages_enable.js <owner/repo>
const puppeteer = require('/home/whu/workspace/servers/chatgpt-browser/node_modules/puppeteer-core');

const REPO = process.argv[2] || 'zhangjianbang-nb/optimal-transport-atlas';

async function visibleButton(page, text) {
  const handles = await page.$$('button');
  for (const h of handles) {
    const box = await h.boundingBox();
    if (!box || box.width === 0) continue;
    const t = (await page.evaluate(el => el.innerText.trim(), h)) || '';
    if (t === text || t.startsWith(text)) return h;
  }
  return null;
}

(async () => {
  const ver = await (await fetch('http://127.0.0.1:9222/json/version')).json();
  const browser = await puppeteer.connect({ browserWSEndpoint: ver.webSocketDebuggerUrl, defaultViewport: null });
  const pages = await browser.pages();
  let page = pages.find(p => p.url().includes('github.com')) || pages[0] || await browser.newPage();
  await page.goto(`https://github.com/${REPO}/settings/pages`, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await new Promise(r => setTimeout(r, 3000));

  let b = await visibleButton(page, 'None');
  console.log('branch-selector:', !!b);
  if (b) { await b.click(); await new Promise(r => setTimeout(r, 900)); }

  // pick main from the popover
  const items = await page.$$('button, [role="menuitem"], li');
  let picked = false;
  for (const h of items) {
    const box = await h.boundingBox();
    if (!box || box.width === 0) continue;
    const t = (await page.evaluate(el => el.innerText.trim(), h)) || '';
    if (t === 'main') { await h.click(); picked = true; break; }
  }
  console.log('main-picked:', picked);
  await new Promise(r => setTimeout(r, 1200));

  // path selector: ensure "/ (root)"
  const pathBtn = await visibleButton(page, '/ (root)');
  if (pathBtn) {
    const t = await page.evaluate(el => el.innerText.trim(), pathBtn);
    if (t !== '/ (root)') { await pathBtn.click(); await new Promise(r => setTimeout(r, 700)); }
  }
  const pathText = await page.evaluate(() => {
    const btns = [...document.querySelectorAll('button')].map(b => b.innerText.trim());
    return btns.filter(t => t.includes('root') || t.includes('docs'));
  });
  console.log('path-buttons:', JSON.stringify(pathText));

  const save = await visibleButton(page, 'Save');
  console.log('save:', !!save);
  if (save) await save.click();
  await new Promise(r => setTimeout(r, 6000));

  await page.reload({ waitUntil: 'domcontentloaded' });
  await new Promise(r => setTimeout(r, 3000));
  const text = await page.evaluate(() => document.body.innerText);
  const lines = text.split('\n').filter(l => /live|published|building|error|Pages|https:\/\//i.test(l)).slice(0, 20);
  console.log('AFTER', JSON.stringify(lines));
  await browser.disconnect();
})().catch(e => { console.error('FAIL', e.message); process.exit(1); });
