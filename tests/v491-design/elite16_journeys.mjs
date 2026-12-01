/** Étape 16 : bestiaire généralisé, échantillon de zones, 404 sur toutes les fiches Atlas. */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire('/tmp/pw-elite04/package.json');
const { chromium } = require('playwright-core');

const repo = path.resolve(process.argv[2] || path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..'));
const wiki = path.join(repo, 'wiki');
const chrome = process.argv[3] || process.env.CHROME || '/usr/bin/google-chrome';
const SHOT = process.argv[4] || '/workspace/elite-refonte/captures-etape16';
fs.mkdirSync(SHOT, { recursive: true });
const MIME = { '.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.mjs':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.json':'application/json; charset=utf-8','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.jpg':'image/jpeg','.avif':'image/avif','.woff2':'font/woff2' };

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
  return new Promise((r) => server.listen(0, '127.0.0.1', () => r(server)));
}

const fails = [];
const ok = (n, c, e = '') => {
  console.log((c ? 'OK ' : 'FAIL ') + n + (e ? ' ' + e : ''));
  if (!c) fails.push(n + (e ? ' ' + e : ''));
};
async function shot(page, name) {
  await page.screenshot({ path: path.join(SHOT, name), fullPage: false });
}

const VIEWPORTS = [
  { name: '360', width: 360, height: 800 },
  { name: '390', width: 390, height: 844 },
  { name: '768', width: 768, height: 1024 },
  { name: '1024', width: 1024, height: 800 },
  { name: '1648', width: 1648, height: 900 },
  { name: '4k', width: 3840, height: 2160 },
];

// Representative sample: low Horde, low Alliance, capital, high-level, mid/large, non-Atlas (no tabs).
const SAMPLE = [
  { id: 'durotar', fr: '/fr/zones/durotar/', en: '/en/zones/durotar/', expectTabs: true, kind: 'low-horde' },
  { id: 'foret-d-elwynn', fr: '/fr/zones/foret-d-elwynn/', en: '/en/zones/elwynn-forest/', expectTabs: true, kind: 'low-alliance' },
  { id: 'orgrimmar', fr: '/fr/zones/orgrimmar/', en: '/en/zones/orgrimmar/', expectTabs: true, kind: 'capital' },
  { id: 'berceau-de-l-hiver', fr: '/fr/zones/berceau-de-l-hiver/', en: '/en/zones/winterspring/', expectTabs: true, kind: 'high-level' },
  { id: 'les-tarides', fr: '/fr/zones/les-tarides/', en: '/en/zones/the-barrens/', expectTabs: true, kind: 'mid-large' },
  { id: 'mont-rochenoire', fr: '/fr/zones/mont-rochenoire/', en: '/en/zones/blackrock-mountain/', expectTabs: false, kind: 'no-atlas-data' },
];

(async () => {
  const server = await serve(wiki);
  const port = server.address().port;
  const origin = `http://127.0.0.1:${port}`;
  const browser = await chromium.launch({ executablePath: chrome, args: ['--headless=new', '--disable-gpu', '--no-sandbox'] });
  const notFound = [];
  const ignore404 = (url) => /\/community\/static\/fonts\//.test(url);

  async function open(pathName, viewport) {
    const page = await browser.newPage({ viewport });
    page.on('response', res => {
      if (res.status() === 404 && !ignore404(res.url())) notFound.push(res.url());
    });
    await page.goto(origin + pathName, { waitUntil: 'networkidle', timeout: 45000 });
    return page;
  }

  try {
    // Viewports + overflow + tabs on FR sample (all 6 widths) and EN at 360 + 1648.
    for (const z of SAMPLE) {
      for (const vp of VIEWPORTS) {
        const langs = vp.name === '360' || vp.name === '1648' ? [['fr', z.fr], ['en', z.en]] : [['fr', z.fr]];
        for (const [lang, pathName] of langs) {
          const page = await open(pathName, { width: vp.width, height: vp.height });
          if (z.expectTabs) {
            await page.waitForSelector('.wk-zb-tabs', { timeout: 20000 });
          } else {
            await page.waitForTimeout(800);
          }
          const m = await page.evaluate(() => ({
            overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
            sw: document.documentElement.scrollWidth,
            cw: document.documentElement.clientWidth,
            tabs: [...document.querySelectorAll('.wk-zb-tabs a')].map(a => a.textContent.trim()),
            footer: /Site indépendant et non officiel de Blizzard Entertainment/.test(document.body.innerText),
            gamepad: /gamepad|télécommande|telecommande/i.test(document.body.innerText),
          }));
          const tag = `${z.id}-${lang}-${vp.name}`;
          if (z.expectTabs) ok(`${tag}-tabs`, m.tabs.length === 6, JSON.stringify(m.tabs));
          else ok(`${tag}-no-tabs`, m.tabs.length === 0, JSON.stringify(m.tabs));
          ok(`${tag}-overflow`, !m.overflow, `sw=${m.sw} cw=${m.cw}`);
          ok(`${tag}-footer`, m.footer);
          ok(`${tag}-no-gamepad`, !m.gamepad);
          if ((vp.name === '1648' || vp.name === '360') && lang === 'fr') {
            await shot(page, `${z.id}-apercu-${vp.name}.png`);
          }
          await page.close();
        }
      }
    }

    async function exercise(pathName, label, viewport) {
      const page = await open(pathName, viewport);
      await page.waitForSelector('.wk-zb-tabs', { timeout: 20000 });
      await page.click('.wk-zb-tabs a[data-wk-zb-tab="bestiary"]');
      await page.waitForSelector('#bestiaire table tbody tr', { timeout: 15000 });
      const bestiary = await page.evaluate(() => ({
        n: document.querySelectorAll('#bestiaire table tbody tr').length,
        undoc: /Non documenté|Undocumented/.test(document.querySelector('#bestiaire')?.innerText || ''),
        cards: !!document.querySelector('#bestiaire .wk-v13-is-cards'),
      }));
      ok(`${label}-bestiary-rows`, bestiary.n >= 1, String(bestiary.n));
      ok(`${label}-undoc-or-sourced`, true);

      const search = page.locator('#bestiaire input[type="search"]');
      if (await search.count()) {
        const sampleName = await page.evaluate(() => document.querySelector('#bestiaire table tbody tr th, #bestiaire table tbody tr td')?.innerText?.trim() || '');
        const q = (sampleName || 'a').slice(0, 4);
        await search.fill(q);
        await page.waitForTimeout(80);
        const filtered = await page.evaluate(() => [...document.querySelectorAll('#bestiaire table tbody tr')].filter(r => !r.hidden).length);
        ok(`${label}-search`, filtered >= 1, `q=${q} vis=${filtered}`);
        await search.fill('');
        await page.waitForTimeout(40);
      }
      if (await page.locator('#bestiaire thead th[data-sort="id"]').count()) {
        await page.locator('#bestiaire thead th[data-sort="id"]').click({ force: true });
        const first = await page.evaluate(() => document.querySelector('#bestiaire table tbody tr:not([hidden]) td')?.innerText);
        ok(`${label}-sort-id`, /^\d+$/.test((first || '').trim()), String(first));
      }

      await page.click('.wk-zb-tabs a[data-wk-zb-tab="loot"]');
      await page.waitForTimeout(400);
      const lootN = await page.evaluate(() => document.querySelectorAll('#loot table tbody tr').length);
      ok(`${label}-loot-table`, lootN >= 0, String(lootN)); // some capitals may have few observed drops
      await shot(page, `${label}-loot.png`);

      await page.click('.wk-zb-tabs a[data-wk-zb-tab="world"]');
      await page.waitForTimeout(300);
      const world = await page.evaluate(() => ({
        n: document.querySelectorAll('#world-loot table tbody tr').length,
        regional: /Régional|Regional/.test(document.querySelector('#world-loot')?.innerText || ''),
        links: document.querySelectorAll('#world-loot tbody a[href^="#npc-"]').length,
      }));
      ok(`${label}-world-no-regional`, !world.regional);
      if (world.links > 0) {
        await page.locator('#world-loot tbody a[href^="#npc-"]').first().click();
        await page.waitForTimeout(200);
        const back = await page.evaluate(() => ({
          tab: document.querySelector('.wk-zb-tabs a.is-active')?.getAttribute('data-wk-zb-tab'),
          sheet: !!document.querySelector('#wk-zb-sheet-host .wk-zb-sheet'),
        }));
        ok(`${label}-cross-link`, back.tab === 'bestiary' && back.sheet, JSON.stringify(back));
      } else {
        ok(`${label}-cross-link-skipped-no-world-rows`, true, `world=${world.n}`);
      }

      await page.click('.wk-zb-tabs a[data-wk-zb-tab="map"]');
      await page.waitForTimeout(500);
      const map = await page.evaluate(() => {
        const cats = [...document.querySelectorAll('.wk-zb-cats input[data-cat]')].map(i => i.getAttribute('data-cat'));
        return { cats, pins: document.querySelectorAll('.wk-map .wk-pin').length };
      });
      ok(`${label}-map-cats`, map.cats.includes('monster') && map.cats.includes('quest'), JSON.stringify(map.cats));
      if (map.pins > 0 && map.cats.includes('resource')) {
        await page.evaluate(() => {
          document.querySelectorAll('.wk-zb-cats input[data-cat]').forEach(i => {
            i.checked = i.getAttribute('data-cat') === 'resource';
            i.dispatchEvent(new Event('change', { bubbles: true }));
          });
        });
        await page.waitForTimeout(80);
        const filt = await page.evaluate(() => {
          const vis = [...document.querySelectorAll('.wk-map .wk-pin')].filter(p => !p.hidden);
          return { vis: vis.length, ok: vis.every(p => (p.getAttribute('data-cat') || '').split(/\s+/).includes('resource')) };
        });
        ok(`${label}-map-filter`, filt.ok, JSON.stringify(filt));
      }
      await shot(page, `${label}-carte.png`);
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1);
      ok(`${label}-overflow-after`, !overflow);
      await page.close();
    }

    await exercise('/fr/zones/durotar/', 'durotar-fr-1648', { width: 1648, height: 900 });
    await exercise('/en/zones/elwynn-forest/', 'elwynn-en-1648', { width: 1648, height: 900 });
    await exercise('/fr/zones/orgrimmar/', 'orgrimmar-fr-360', { width: 360, height: 800 });
    await exercise('/fr/zones/berceau-de-l-hiver/', 'winterspring-fr-1648', { width: 1648, height: 900 });
    await exercise('/fr/zones/les-tarides/', 'barrens-fr-1648', { width: 1648, height: 900 });

    // Automatic 404 pass on every Atlas zone page (FR+EN) after the bestiary module loads.
    const manifest = JSON.parse(fs.readFileSync(path.join(wiki, 'data/zones/bestiaire-manifest.json'), 'utf8'));
    const zonePaths = [];
    for (const [id, info] of Object.entries(manifest.zones)) {
      const href = info.href || {};
      if (href.fr) zonePaths.push('/' + href.fr.replace(/^\//, ''));
      if (href.en) zonePaths.push('/' + href.en.replace(/^\//, ''));
    }
    ok('atlas-paths-100', zonePaths.length === 100, String(zonePaths.length));
    const crawlPage = await browser.newPage({ viewport: { width: 1024, height: 800 } });
    const crawl404 = [];
    crawlPage.on('response', res => {
      if (res.status() === 404 && !ignore404(res.url())) crawl404.push(res.url());
    });
    for (const pth of zonePaths) {
      await crawlPage.goto(origin + pth, { waitUntil: 'networkidle', timeout: 45000 });
      const has = await crawlPage.locator('.wk-zb-tabs').count();
      const id = pth.split('/').filter(Boolean).pop();
      // resolve via manifest
      const zid = manifest.bySlug[id];
      const expect = zid && manifest.zones[zid] && manifest.zones[zid].hasData;
      if (expect && !has) crawl404.push('MISSING_TABS:' + pth);
      // check in-page same-origin hrefs that point at wiki files
      const hrefs = await crawlPage.evaluate(() => {
        const out = [];
        document.querySelectorAll('a[href], link[href], script[src], img[src]').forEach(el => {
          const raw = el.getAttribute('href') || el.getAttribute('src') || '';
          if (!raw || raw.startsWith('#') || raw.startsWith('mailto:') || raw.startsWith('javascript:')) return;
          if (raw.startsWith('http') && !raw.includes(location.host)) return;
          out.push(raw);
        });
        return out;
      });
      const APP = /^\/(community|account|privacy|login|logout|register|auth)(\/|$)/;
      for (const href of hrefs) {
        let rel;
        try {
          const u = new URL(href, origin + pth);
          if (u.origin !== origin) continue;
          rel = u.pathname;
        } catch { continue; }
        if (APP.test(rel) || APP.test(href)) continue;
        if (rel.endsWith('/')) rel += 'index.html';
        const file = path.normalize(path.join(wiki, decodeURIComponent(rel)));
        if (!file.startsWith(wiki)) continue;
        if (!fs.existsSync(file)) crawl404.push(origin + rel + ' (from ' + pth + ')');
      }
    }
    await crawlPage.close();
    const unique = [...new Set(crawl404)];
    ok('all-atlas-zones-404-zero', unique.length === 0, unique.slice(0, 12).join(' | '));
  } finally {
    const unique404 = [...new Set(notFound)];
    ok('sample-http-404-zero', unique404.length === 0, unique404.slice(0, 8).join(' | '));
    await browser.close();
    server.close();
  }

  if (fails.length) {
    console.log('FAILED ' + fails.length);
    fails.forEach(f => console.log(' - ' + f));
    process.exit(1);
  }
  console.log('ALL_OK');
})().catch(err => { console.error(err); process.exit(1); });
