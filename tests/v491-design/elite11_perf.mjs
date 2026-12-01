/** Étape 11 : mesures locales reproductibles (poids, requêtes, LCP/CLS). */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire('/tmp/pw-elite04/package.json');
const { chromium } = require('playwright-core');

const wiki = path.resolve(process.argv[2] || path.resolve(path.dirname(new URL(import.meta.url).pathname), '../../wiki'));
const chrome = process.argv[3] || '/usr/bin/google-chrome';
const OUT = process.argv[4] || '/workspace/elite-refonte/captures-etape11/avant';
const SHOT = process.argv[5] === 'shots';
fs.mkdirSync(OUT, { recursive: true });
const MIME = { '.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.mjs':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.json':'application/json; charset=utf-8','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.jpg':'image/jpeg','.avif':'image/avif','.woff2':'font/woff2','.xml':'application/xml','.txt':'text/plain','.gz':'application/gzip' };

function serve(root) {
  const server = http.createServer((req, res) => {
    const u = new URL(req.url, 'http://127.0.0.1');
    let rel = decodeURIComponent(u.pathname);
    if (rel.endsWith('/')) rel += 'index.html';
    const file = path.normalize(path.join(root, rel));
    if (!file.startsWith(root)) { res.writeHead(403); res.end(); return; }
    fs.readFile(file, (err, data) => {
      if (err) { res.writeHead(err.code === 'ENOENT' ? 404 : 500); res.end(); return; }
      res.writeHead(200, { 'content-type': MIME[path.extname(file)] || 'application/octet-stream', 'cache-control': 'no-store' });
      res.end(data);
    });
  });
  return new Promise(r => server.listen(0, '127.0.0.1', () => r(server)));
}

const PAGES = [
  ['accueil-fr', '/fr/'],
  ['actualites-fr', '/fr/actualites/'],
  ['encyclopedie-fr', '/fr/encyclopedie/'],
  ['fiche-creature-fr', '/fr/creatures/hogger-448/'],
  ['fiche-zone-fr', '/fr/zones/durotar/'],
  ['atlas-fr', '/fr/guides/atlas-mondial/'],
  ['leveling-fr', '/fr/guides/generateur-de-leveling/'],
  ['armurerie-fr', '/fr/guides/armurerie/'],
  ['sources-fr', '/fr/sources-et-licences/'],
];

function bucket(url) {
  const p = url.split('?')[0].toLowerCase();
  if (/\.(css)$/.test(p)) return 'css';
  if (/\.(js|mjs)$/.test(p)) return 'js';
  if (/\.(png|jpe?g|webp|avif|gif|svg)$/.test(p)) return 'img';
  if (/\.(woff2?|ttf|otf)$/.test(p)) return 'font';
  if (/\.(json)$/.test(p)) return 'json';
  if (/\.(html?)$/.test(p) || p.endsWith('/')) return 'html';
  return 'other';
}

(async () => {
  const server = await serve(wiki);
  const base = `http://127.0.0.1:${server.address().port}`;
  const browser = await chromium.launch({ executablePath: chrome, args: ['--no-sandbox', '--disable-dev-shm-usage'] });
  const report = [];
  const ctx = await browser.newContext({ viewport: { width: 1648, height: 928 }, locale: 'fr-FR' });
  const page = await ctx.newPage();
  await page.addInitScript(() => {
    try {
      new PerformanceObserver((list) => { window.__lcp = list.getEntries().at(-1)?.startTime; }).observe({ type: 'largest-contentful-paint', buffered: true });
      window.__cls = 0;
      new PerformanceObserver((list) => {
        for (const e of list.getEntries()) if (!e.hadRecentInput) window.__cls += e.value;
      }).observe({ type: 'layout-shift', buffered: true });
    } catch {}
  });
  for (const [name, url] of PAGES) {
    await page.goto(base + url, { waitUntil: 'networkidle', timeout: 60000 });
    await page.waitForTimeout(1200);
    const st = await page.evaluate(() => {
      const nav = performance.getEntriesByType('navigation')[0];
      const paints = Object.fromEntries(performance.getEntriesByType('paint').map(p => [p.name, Math.round(p.startTime)]));
      const res = performance.getEntriesByType('resource').map(r => ({
        name: r.name, type: r.initiatorType, encoded: r.encodedBodySize, transfer: r.transferSize, duration: Math.round(r.duration),
      }));
      const lcpEntries = performance.getEntriesByType('largest-contentful-paint');
      return {
        paints,
        lcp: window.__lcp ?? lcpEntries.at(-1)?.startTime ?? null,
        lcpTag: lcpEntries.at(-1)?.element ? lcpEntries.at(-1).element.tagName : (lcpEntries.at(-1)?.url || null),
        cls: window.__cls ?? null,
        nav: nav ? { dcl: nav.domContentLoadedEventEnd, load: nav.loadEventEnd, transfer: nav.transferSize } : null,
        resources: res,
        overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 2,
        encyCss: [...document.querySelectorAll('link[rel=stylesheet]')].some(l => /wk-ency\.css/.test(l.href)),
        ficheCss: [...document.querySelectorAll('link[rel=stylesheet]')].some(l => /wk-fiche\.css/.test(l.href)),
      };
    });
    const buckets = { css: { n: 0, bytes: 0 }, js: { n: 0, bytes: 0 }, img: { n: 0, bytes: 0 }, font: { n: 0, bytes: 0 }, json: { n: 0, bytes: 0 }, html: { n: 0, bytes: 0 }, other: { n: 0, bytes: 0 } };
    for (const r of st.resources) {
      const b = bucket(r.name);
      buckets[b].n += 1;
      buckets[b].bytes += (r.encoded || r.transfer || 0);
    }
    const totalBytes = Object.values(buckets).reduce((s, x) => s + x.bytes, 0);
    const row = {
      name, url,
      requests: st.resources.length + 1,
      totalBytes,
      buckets,
      lcp_ms: st.lcp == null ? null : Math.round(st.lcp),
      cls: st.cls == null ? null : Math.round(st.cls * 1000) / 1000,
      fcp_ms: st.paints['first-contentful-paint'] ?? null,
      dcl_ms: st.nav ? Math.round(st.nav.dcl) : null,
      overflow: st.overflow,
      encyCss: st.encyCss,
      ficheCss: st.ficheCss,
    };
    report.push(row);
    console.log(name, 'req', row.requests, 'bytes', row.totalBytes, 'css', buckets.css, 'js', buckets.js, 'img', buckets.img, 'json', buckets.json, 'LCP', row.lcp_ms, 'CLS', row.cls, 'ency/fiche', st.encyCss, st.ficheCss);
    if (SHOT) {
      await page.screenshot({ path: path.join(OUT, `${name}-1648x928.png`), fullPage: false });
    }
  }
  await ctx.close();
  await browser.close();
  server.close();
  fs.writeFileSync(path.join(OUT, 'perf.json'), JSON.stringify({ measuredAt: new Date().toISOString(), viewport: [1648, 928], cache: 'no-store', local: true, note: 'Mesure Playwright locale, transferSize peut être 0 sur localhost ; bytes = encodedBodySize. LCP/CLS PerformanceObserver. Comparables uniquement dans ces conditions.', report }, null, 2));
  console.log('WROTE', path.join(OUT, 'perf.json'));
})().catch((e) => { console.error(e); process.exit(2); });
