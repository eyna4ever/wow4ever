/** Étape 09 : captures desktop/mobile des outils (leveling, talents, atlas, métiers, carte de zone). */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire('/tmp/pw-elite04/package.json');
const { chromium } = require('playwright-core');

const wiki = path.resolve(process.argv[2] || path.resolve(path.dirname(new URL(import.meta.url).pathname), '../../wiki'));
const chrome = process.argv[3] || '/usr/bin/google-chrome';
const SHOT = process.argv[4] || '/workspace/elite-refonte/captures-etape09';
fs.mkdirSync(SHOT, { recursive: true });
const MIME = { '.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.mjs':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.json':'application/json; charset=utf-8','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.jpg':'image/jpeg','.woff2':'font/woff2','.xml':'application/xml','.txt':'text/plain' };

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
  ['leveling', '/fr/guides/generateur-de-leveling/', '.wk-lvl, #wk-lvl-root'],
  ['talents', '/fr/guides/simulateur-de-talents/', '.wk-tal, #wk-tal-root'],
  ['atlas', '/fr/guides/atlas-mondial/', '#wk-atlas-root, .wk-map'],
  ['metiers', '/fr/metiers/recettes-forge/', '.wk-craft, article.v2-article'],
  ['carte-zone', '/fr/zones/durotar/', '.wk-map, .wk-map-frame'],
];

(async () => {
  const server = await serve(wiki);
  const base = `http://127.0.0.1:${server.address().port}`;
  const browser = await chromium.launch({ executablePath: chrome, args: ['--no-sandbox', '--disable-dev-shm-usage'] });
  const views = [[1648, 928], [390, 844]];
  for (const [w, h] of views) {
    const ctx = await browser.newContext({ viewport: { width: w, height: h }, locale: 'fr-FR' });
    const page = await ctx.newPage();
    for (const [name, url, sel] of PAGES) {
      await page.goto(base + url, { waitUntil: 'networkidle', timeout: 45000 });
      await page.waitForTimeout(800);
      const st = await page.evaluate((selector) => {
        const shell = document.querySelector('.wk-ds-shell');
        const overflow = document.documentElement.scrollWidth > document.documentElement.clientWidth + 2;
        const toolsCss = [...document.querySelectorAll('link[rel=stylesheet]')].some(l => /wk-tools\.css/.test(l.href));
        const bg = shell ? getComputedStyle(shell).backgroundColor : '';
        return {
          shell: !!shell,
          density: shell && shell.getAttribute('data-wk-density'),
          densBtns: document.querySelectorAll('[data-wk-density-value]').length,
          overflow,
          toolsCss,
          hasUi: !!document.querySelector(selector),
          bg,
        };
      }, sel);
      ok(`${name}-${w}x${h}`, st.hasUi && st.toolsCss && !st.overflow, JSON.stringify(st));
      // shell/density required on dedicated tool pages; recipe/zone may get it via JS
      if (name === 'leveling' || name === 'talents' || name === 'atlas') {
        ok(`${name}-shell-${w}x${h}`, st.shell && st.densBtns === 4, JSON.stringify(st));
      }
      await page.screenshot({ path: path.join(SHOT, `${name}-${w}x${h}.png`), fullPage: false });
    }
    await ctx.close();
  }
  // 4 densités on leveling desktop
  const ctx = await browser.newContext({ viewport: { width: 1648, height: 928 }, locale: 'fr-FR' });
  const page = await ctx.newPage();
  await page.goto(base + '/fr/guides/generateur-de-leveling/', { waitUntil: 'networkidle' });
  await page.waitForTimeout(600);
  for (const mode of ['ultra', 'compact', 'confort', 'tv']) {
    await page.click(`[data-wk-density-value="${mode}"]`);
    await page.waitForTimeout(120);
    const applied = await page.getAttribute('.wk-ds-shell', 'data-wk-density');
    ok(`density-${mode}`, applied === mode, applied);
    await page.screenshot({ path: path.join(SHOT, `leveling-1648x928-density-${mode}.png`), fullPage: false });
  }
  await ctx.close();
  await browser.close();
  server.close();
  fs.writeFileSync(path.join(SHOT, 'report.json'), JSON.stringify({ fails, ok: fails.length === 0 }, null, 2));
  console.log(fails.length ? 'PLAYWRIGHT FAIL ' + fails.length : 'PLAYWRIGHT OK', SHOT);
  process.exit(fails.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
