// Screenshots and checks for wish-machine.com, run against a local static server of the repo root.
//
// WHY: the review needs each page at 1280 and at 390 (the 390 one inside an iframe, because headless Chrome
//      will not make a window that narrow), and proof that pages make no requests outside the site and that
//      every link answers. One Chrome over the DevTools protocol gives all three in one pass.
// Flow: start Chrome -> for each page: 1280 full page, 390 first screen, 390 full page (via frame390.html)
//       -> log every request, error and link -> fetch each link once -> print a report.
// Usage: node deploy/review/shoot.mjs --base http://127.0.0.1:8259 --out <dir> [--pages home,brand] [--widths 1280,390] [--dpr 2] [--links]
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync, rmSync } from 'node:fs';

const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const PAGES = { home: '/', products: '/products/', wishstar: '/products/wishstar/', about: '/about/', contact: '/contact/',
  brand: '/brand/', privacy: '/privacy/', terms: '/terms/', '404': '/404.html' };

// --key value pairs; flags without a value are true
const argv = process.argv.slice(2), opt = {};
for (let i = 0; i < argv.length; i++) if (argv[i].startsWith('--')) opt[argv[i].slice(2)] = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : true;
const base = opt.base || 'http://127.0.0.1:8259', out = opt.out || 'shots', dpr = Number(opt.dpr || 1);
const pages = opt.pages ? opt.pages.split(',') : Object.keys(PAGES);
const widths = (opt.widths || '1280,390').split(',').map(Number);
const sleep = ms => new Promise(r => setTimeout(r, ms));
mkdirSync(out, { recursive: true });

// A throwaway profile and a random port, so two runs never share state.
const port = 9300 + Math.floor(Math.random() * 600), prof = `/tmp/sys3-259/chrome-${port}`;
const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, '--hide-scrollbars',
  '--disable-gpu', '--no-first-run', '--no-default-browser-check', 'about:blank'], { stdio: 'ignore' });
let info;
for (let i = 0; i < 100 && !info; i++) { try { info = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json(); } catch { await sleep(100); } }
if (!info) throw new Error('Chrome did not start');

// Minimal DevTools client: numbered calls, everything else goes to the listeners.
const ws = new WebSocket(info.webSocketDebuggerUrl);
await new Promise(r => { ws.onopen = r; });
let seq = 0;
const pending = new Map(), listeners = new Set();
ws.onmessage = ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(JSON.stringify(m.error))) : p.res(m.result); }
  else for (const fn of listeners) fn(m);
};
const send = (method, params = {}, sessionId) => {
  const id = ++seq;
  ws.send(JSON.stringify({ id, method, params, sessionId }));
  return new Promise((res, rej) => pending.set(id, { res, rej }));
};
const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
const s = (m, p) => send(m, p, sessionId);
for (const d of ['Page', 'Network', 'Runtime', 'Log']) await s(`${d}.enable`);

// Everything the page asks for, and anything that went wrong, tagged with the page being shot.
let current = '';
const requests = [], problems = [], links = new Set();
listeners.add(m => {
  if (m.sessionId !== sessionId) return;
  const p = m.params;
  if (m.method === 'Network.requestWillBeSent') requests.push([current, p.request.url]);
  if (m.method === 'Network.responseReceived' && p.response.status >= 400) problems.push(`${current}: HTTP ${p.response.status} ${p.response.url}`);
  if (m.method === 'Network.loadingFailed' && !p.canceled) problems.push(`${current}: load failed ${p.errorText}`);
  if (m.method === 'Runtime.exceptionThrown') problems.push(`${current}: exception ${p.exceptionDetails.text}`);
  if (m.method === 'Log.entryAdded' && p.entry.level === 'error') problems.push(`${current}: ${p.entry.text} ${p.entry.url || ''}`);
});

const evalv = async expr => (await s('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true })).result.value;

// Navigate and wait for the load event, the fonts and every image (lazy ones too, once they are in view).
async function load(url) {
  const loaded = new Promise(r => { const fn = m => { if (m.sessionId === sessionId && m.method === 'Page.loadEventFired') { listeners.delete(fn); r(); } }; listeners.add(fn); });
  await s('Page.navigate', { url });
  await loaded;
  await evalv('document.fonts.ready.then(() => 1)');
}
const IMAGES_DONE = `(() => { const f = document.querySelector('iframe'), d = f ? f.contentDocument : document;
  return Promise.all([...d.images].map(i => i.complete ? 1 : new Promise(r => { i.onload = i.onerror = r; }))).then(() => d.images.length); })()`;

async function capture(file, width, height) {
  await s('Emulation.setDeviceMetricsOverride', { width: width === 390 ? 600 : width, height, deviceScaleFactor: dpr, mobile: false });
  await sleep(200);
  await evalv(IMAGES_DONE);
  await sleep(100);
  const r = await s('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: 0, y: 0, width, height, scale: 1 } });
  writeFileSync(file, Buffer.from(r.data, 'base64'));
}

for (const name of pages) {
  const path = PAGES[name];
  current = name;
  if (widths.includes(1280)) {
    await s('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: dpr, mobile: false });
    // --hash: the original one-file A version routes with #/products etc. instead of real paths
    await load(opt.hash ? `${base}/#${path === '/' ? '/' : path.replace(/\/$/, '')}` : base + path);
    for (const h of await evalv('[...document.querySelectorAll("a[href]")].map(a => a.href)')) links.add(h);
    // --rects: where every card, heading, line and button of the visible page sits, to prove a reskin kept the layout
    if (opt.rects) {
      const rects = await evalv(`[...document.querySelectorAll('main:not([hidden]) :is(.card,h1,h2,p,.btn,.tag,figcaption,.scr)')]
        .map(e => { const r = e.getBoundingClientRect(); return [e.tagName.toLowerCase() + '.' + [...e.classList].join('.'), Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)].join(' '); })`);
      writeFileSync(`${out}/${name}-rects.txt`, rects.join('\n') + '\n');
    }
    const h = await evalv('document.documentElement.scrollHeight');
    await capture(`${out}/${name}-1280.png`, 1280, h);
  }
  if (widths.includes(390)) {
    for (const [tag, h0] of [['390', 844], ['390-full', 0]]) {
      await s('Emulation.setDeviceMetricsOverride', { width: 600, height: 900, deviceScaleFactor: dpr, mobile: false });
      await load(`${base}/deploy/review/frame390.html?u=${encodeURIComponent(path)}${h0 ? `&h=${h0}` : ''}`);
      let h;
      for (let i = 0; i < 100 && !(h = await evalv('document.body.dataset.ready')); i++) await sleep(100);
      // the iframe really is 390 wide inside: record what the page itself sees
      const iw = await evalv('document.querySelector("iframe").contentWindow.innerWidth');
      if (iw !== 390) problems.push(`${name}: iframe innerWidth ${iw}`);
      await capture(`${out}/${name}-${tag}.png`, 390, parseInt(h, 10));
    }
  }
  console.log('shot', name);
}

// --states: the home page with real keyboard focus and a real mouse over things, one crop per state.
// Real Tab presses and mouse moves, not forced pseudo-classes, so :focus-visible and :has() behave as for a person.
if (opt.states) {
  current = 'states';
  const key = async () => {
    for (const type of ['keyDown', 'keyUp']) await s('Input.dispatchKeyEvent', { type, key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 });
  };
  const box = async sel => evalv(`(() => { const r = document.querySelector(${JSON.stringify(sel)}).getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; })()`);
  // [file, how many Tabs from the top (0: none), selector to hover (or null), crop box in CSS px]
  const states = [
    ['focus-nav', 3, null, [880, 0, 400, 76]],
    ['focus-btn', 5, null, [40, 340, 800, 490]],
    ['focus-card', 6, null, [40, 825, 410, 420]],
    ['focus-mail', 8, null, [40, 1235, 800, 170]],
    ['hover-nav', 0, '.nav a[href="/about/"]', [880, 0, 400, 76]],
    ['hover-curve', 0, '.bento .curve', [40, 340, 800, 490]],
    ['hover-foot', 0, '.foot a[href="/terms/"]', [700, 1460, 580, 90]],
  ];
  for (const [file, tabs, hover, [x, y, w, h]] of states) {
    await s('Emulation.setDeviceMetricsOverride', { width: 1280, height: 1600, deviceScaleFactor: dpr, mobile: false });
    await load(base + '/');
    for (let i = 0; i < tabs; i++) await key();
    if (hover) {
      const [bx, by, bw, bh] = await box(hover);
      await s('Input.dispatchMouseEvent', { type: 'mouseMoved', x: bx + bw / 2, y: by + bh / 2 });
    }
    await sleep(600);  // hover transitions are .15s and .35s
    const r = await s('Page.captureScreenshot', { format: 'png', clip: { x, y, width: w, height: h, scale: 1 } });
    writeFileSync(`${out}/state-${file}.png`, Buffer.from(r.data, 'base64'));
    console.log('state', file, await evalv('document.activeElement && (document.activeElement.textContent || "").trim().slice(0, 30)'));
  }
}

// Requests: anything not from the local server (data: URIs are inside the page) is an outside request.
const outside = requests.filter(([, u]) => !u.startsWith(base) && !u.startsWith('data:'));
console.log(`\nrequests: ${requests.length}, outside the site: ${outside.length}`);
for (const [p, u] of outside) console.log('  OUTSIDE', p, u);
for (const p of problems) console.log('  PROBLEM', p);

// Links: every internal one must answer 200 from the local server; outside ones are fetched once and reported.
if (opt.links) {
  console.log(`\nlinks: ${links.size}`);
  for (const u of [...links].sort()) {
    if (u.startsWith('mailto:')) { console.log('  mailto', u); continue; }
    try {
      const r = await fetch(u, { redirect: 'follow' });
      console.log(`  ${r.status} ${u}${r.url !== u ? ` -> ${r.url}` : ''}`);
    } catch (e) { console.log(`  ERR ${u} ${e.message}`); }
  }
}

await send('Browser.close').catch(() => {});
chrome.kill();
await new Promise(r => { chrome.on("exit", r); setTimeout(r, 3000); });
rmSync(prof, { recursive: true, force: true });
