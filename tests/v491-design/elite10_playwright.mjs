/** Étape 10 : captures desktop/mobile de l’armurerie (flag off) et du bouton d’accueil. */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire('/tmp/pw-elite04/package.json');
const { chromium } = require('playwright-core');

const wiki = path.resolve(process.argv[2] || path.resolve(path.dirname(new URL(import.meta.url).pathname), '../../wiki'));
const chrome = process.argv[3] || '/usr/bin/google-chrome';
const SHOT = process.argv[4] || '/workspace/elite-refonte/captures-etape10';
fs.mkdirSync(SHOT, { recursive: true });
const MIME = { '.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.mjs':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.json':'application/json; charset=utf-8','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.jpg':'image/jpeg','.avif':'image/avif','.woff2':'font/woff2','.xml':'application/xml','.txt':'text/plain' };

function serve(root) {
  const server = http.createServer((req, res) => {
    const u = new URL(req.url, 'http://127.0.0.1');
    let rel = decodeURIComponent(u.pathname);
    if (rel.endsWith('/')) rel += 'index.html';
    const file = path.normalize(path.join(root, rel));
    if (!file.startsWith(root)) { res.writeHead(403); res.end(); return; }
    fs.readFile(file, (err, data) => {
      if (err) { res.writeHead(err.code === 'ENOENT' ? 404 : 500); res.end(); return; }
      res.writeHead(200, { 'content-type': MIME[path.extname(file)] || 'application/octet-stream' });
      res.end(data);
    });
  });
  return new Promise(r => server.listen(0, '127.0.0.1', () => r(server)));
}

const fails = [];
const ok = (n, c, e='') => { if (c) console.log('OK', n, e); else { console.log('FAIL', n, e); fails.push(n+' '+e); } };

const PAGES = [
  ['armurerie-fr', '/fr/guides/armurerie/', true],
  ['armory-en', '/en/guides/armory/', true],
  ['accueil-fr', '/fr/', false],
  ['accueil-en', '/en/', false],
];

(async () => {
  const server = await serve(wiki);
  const base = `http://127.0.0.1:${server.address().port}`;
  const browser = await chromium.launch({ executablePath: chrome, args: ['--no-sandbox', '--disable-dev-shm-usage'] });
  const views = [[1648, 928], [1440, 900], [768, 1024], [390, 844]];
  for (const [w, h] of views) {
    const ctx = await browser.newContext({ viewport: { width: w, height: h }, locale: 'fr-FR' });
    const page = await ctx.newPage();
    const requests = [];
    page.on('request', (req) => requests.push(req.url()));
    for (const [name, url, isArmory] of PAGES) {
      requests.length = 0;
      await page.goto(base + url, { waitUntil: 'networkidle', timeout: 45000 });
      await page.waitForTimeout(400);
      const st = await page.evaluate((armory) => {
        const shell = document.querySelector('.wk-ds-shell');
        const overflow = document.documentElement.scrollWidth > document.documentElement.clientWidth + 2;
        const robots = document.querySelector('meta[name="robots"]');
        const enabled = document.querySelector('[data-wk-armory-root]')?.getAttribute('data-wk-armory-enabled');
        const btn = [...document.querySelectorAll('button')].find((b) => /Armurerie \(non disponible\)|Armory \(not available\)/.test(b.textContent || ''));
        const assoc = [...document.querySelectorAll('button')].filter((b) => b.disabled);
        const h1 = document.querySelector('h1');
        return {
          shell: !!shell,
          dens: document.querySelectorAll('[data-wk-density-value]').length,
          overflow,
          robots: robots ? robots.getAttribute('content') : null,
          enabled,
          homeBtnDisabled: btn ? btn.disabled && btn.getAttribute('aria-disabled') === 'true' : null,
          disabledCount: assoc.length,
          bg: getComputedStyle(document.body).backgroundColor,
          h1: h1 ? h1.textContent.trim() : '',
        };
      }, isArmory);
      const ext = requests.some((u) => /blizzard\.com|battle\.net/i.test(u));
      ok(`${name}-${w}x${h}`, st.shell && st.dens === 4 && !st.overflow && !ext, JSON.stringify(st));
      if (isArmory) {
        ok(`${name}-noindex-${w}x${h}`, st.robots === 'noindex,nofollow' && st.enabled === 'false', JSON.stringify(st));
      } else {
        ok(`${name}-btn-${w}x${h}`, st.homeBtnDisabled === true, JSON.stringify(st));
      }
      await page.screenshot({ path: path.join(SHOT, `${name}-${w}x${h}.png`), fullPage: false });
    }
    await ctx.close();
  }
  // 4 densités + 360 / 4K overflow on FR armory
  const ctx = await browser.newContext({ viewport: { width: 1648, height: 928 }, locale: 'fr-FR' });
  const page = await ctx.newPage();
  await page.goto(base + '/fr/guides/armurerie/', { waitUntil: 'networkidle' });
  await page.waitForTimeout(400);
  for (const mode of ['ultra', 'compact', 'confort', 'tv']) {
    await page.click(`[data-wk-density-value="${mode}"]`, { force: true });
    await page.waitForTimeout(120);
    const applied = await page.getAttribute('.wk-ds-shell', 'data-wk-density');
    ok(`density-${mode}`, applied === mode, applied);
    await page.screenshot({ path: path.join(SHOT, `armurerie-fr-1648x928-density-${mode}.png`), fullPage: false });
  }
  await ctx.close();
  for (const [w, h] of [[360, 800], [3840, 2160]]) {
    const c = await browser.newContext({ viewport: { width: w, height: h } });
    const p = await c.newPage();
    await p.goto(base + '/fr/guides/armurerie/', { waitUntil: 'networkidle' });
    const overflow = await p.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 2);
    ok(`overflow-${w}x${h}`, !overflow, String(overflow));
    await p.screenshot({ path: path.join(SHOT, `armurerie-fr-${w}x${h}.png`), fullPage: false });
    await c.close();
  }
  await browser.close();
  server.close();
  fs.writeFileSync(path.join(SHOT, 'report.json'), JSON.stringify({ fails, ok: fails.length === 0 }, null, 2));
  console.log(fails.length ? 'PLAYWRIGHT FAIL ' + fails.length + '\n' + fails.join('\n') : 'PLAYWRIGHT OK', SHOT);
  process.exit(fails.length ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
