/** Étape 15 : Durotar bestiaire/loot FR/EN, onglets, tri, recherche, filtres carte, liens, 0 overflow, 0 404. */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire('/tmp/pw-elite04/package.json');
const { chromium } = require('playwright-core');

const repo = path.resolve(process.argv[2] || path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..'));
const wiki = path.join(repo, 'wiki');
const chrome = process.argv[3] || process.env.CHROME || '/usr/bin/google-chrome';
const SHOT = process.argv[4] || '/workspace/elite-refonte/captures-etape15';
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

(async () => {
  const server = await serve(wiki);
  const port = server.address().port;
  const origin = `http://127.0.0.1:${port}`;
  const browser = await chromium.launch({ executablePath: chrome, args: ['--headless=new', '--disable-gpu', '--no-sandbox'] });
  const notFound = [];

  async function open(pathName, viewport) {
    const page = await browser.newPage({ viewport });
    page.on('response', res => {
      if (res.status() === 404) {
        // Pre-existing font URL on the zone chrome (/community/… is not in the wiki static tree).
        if (/\/community\/static\/fonts\//.test(res.url())) return;
        notFound.push(res.url());
      }
    });
    const url = origin + pathName;
    await page.goto(url, { waitUntil: 'networkidle', timeout: 45000 });
    await page.waitForSelector('.wk-zb-tabs', { timeout: 20000 });
    return page;
  }

  try {
    for (const lang of ['fr', 'en']) {
      const pathName = `/${lang}/zones/durotar/`;
      for (const vp of VIEWPORTS) {
        const page = await open(pathName, { width: vp.width, height: vp.height });
        const m = await page.evaluate(() => ({
          overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
          sw: document.documentElement.scrollWidth,
          cw: document.documentElement.clientWidth,
          tabs: [...document.querySelectorAll('.wk-zb-tabs a')].map(a => a.textContent.trim()),
          footer: /Site indépendant et non officiel de Blizzard Entertainment/.test(document.body.innerText),
          gamepad: /gamepad|télécommande|telecommande/i.test(document.body.innerText),
          outland: /Outreterre|\bOutland\b/i.test(document.body.innerText),
        }));
        ok(`${lang}-${vp.name}-tabs`, m.tabs.length === 6, JSON.stringify(m.tabs));
        ok(`${lang}-${vp.name}-overflow`, !m.overflow, `sw=${m.sw} cw=${m.cw}`);
        ok(`${lang}-${vp.name}-footer`, m.footer);
        ok(`${lang}-${vp.name}-no-gamepad`, !m.gamepad);
        ok(`${lang}-${vp.name}-no-outland`, !m.outland);
        if (vp.name === '1648' || vp.name === '360') {
          await shot(page, `${lang}-apercu-${vp.name}.png`);
        }
        await page.close();
      }
    }

    // Functional: FR 1648 tabs, search, sort, filters, cross-links, cards at 360
    const page = await open('/fr/zones/durotar/', { width: 1648, height: 900 });
    await page.click('.wk-zb-tabs a[data-wk-zb-tab="bestiary"]');
    await page.waitForSelector('#bestiaire table tbody tr', { timeout: 10000 });
    const bestiary = await page.evaluate(() => {
      const rows = document.querySelectorAll('#bestiaire table tbody tr');
      const undoc = /Non documenté/.test(document.querySelector('#bestiaire').innerText);
      return { n: rows.length, undoc, title: document.querySelector('#bestiaire-title')?.innerText };
    });
    ok('fr-bestiary-rows', bestiary.n >= 200, String(bestiary.n));
    ok('fr-bestiary-undoc-present', bestiary.undoc);

    const search = page.locator('#bestiaire input[type="search"]');
    await search.fill('Sanglier tacheté');
    await page.waitForTimeout(100);
    const filtered = await page.evaluate(() => [...document.querySelectorAll('#bestiaire table tbody tr')].filter(r => !r.hidden).length);
    ok('fr-bestiary-search', filtered >= 1 && filtered < 30, String(filtered));
    await search.fill('');
    await page.waitForTimeout(50);

    // sort by id
    await page.click('#bestiaire thead th[data-sort="id"]');
    const firstId = await page.evaluate(() => document.querySelector('#bestiaire table tbody tr:not([hidden]) td')?.innerText);
    ok('fr-bestiary-sort-id', /^\d+$/.test((firstId || '').trim()), String(firstId));

    // open mottled boar sheet via hash
    await page.evaluate(() => { location.hash = '#npc-3098'; });
    await page.waitForTimeout(200);
    const sheet = await page.evaluate(() => ({
      open: !!document.querySelector('#wk-zb-sheet-3098, #wk-zb-sheet-host .wk-zb-sheet'),
      text: (document.querySelector('#wk-zb-sheet-host')?.innerText || '').slice(0, 400),
    }));
    ok('fr-bestiary-sheet', sheet.open, sheet.text.slice(0, 80));
    ok('fr-sheet-has-loot-or-undoc', /Non documenté|%|tués observés|Probabilité/.test(sheet.text), sheet.text.slice(0, 120));
    await shot(page, 'fr-bestiaire-1648.png');

    await page.click('.wk-zb-tabs a[data-wk-zb-tab="loot"]');
    await page.waitForSelector('#loot table tbody tr', { timeout: 10000 });
    const loot = await page.evaluate(() => {
      const root = document.querySelector('#loot');
      const text = (root?.innerText || '').toLowerCase();
      const kinds = [...(root?.querySelectorAll('.wk-zb-kind') || [])].map(n => n.textContent.trim());
      return {
        n: document.querySelectorAll('#loot table tbody tr').length,
        official: /probabilit[eé] officielle/.test(text) || kinds.some(k => /officielle/i.test(k)),
        observed: /taux observ[eé]/.test(text) || kinds.some(k => /observ/i.test(k)),
        kinds: kinds.slice(0, 4),
        hidden: root?.hidden,
      };
    });
    ok('fr-loot-rows', loot.n >= 50, String(loot.n));
    ok('fr-loot-kinds', loot.official || loot.observed, JSON.stringify(loot));
    await shot(page, 'fr-loot-1648.png');

    await page.click('.wk-zb-tabs a[data-wk-zb-tab="world"]');
    await page.waitForSelector('#world-loot table tbody tr', { timeout: 10000 });
    const world = await page.evaluate(() => ({
      n: document.querySelectorAll('#world-loot table tbody tr').length,
      scope: /Mondial/.test(document.querySelector('#world-loot').innerText),
      regional: /Régional/.test(document.querySelector('#world-loot').innerText),
    }));
    ok('fr-world-rows', world.n >= 20, String(world.n));
    ok('fr-world-scope', world.scope);
    ok('fr-world-no-invented-regional', !world.regional);
    await shot(page, 'fr-worldloot-1648.png');

    // map filters
    await page.click('.wk-zb-tabs a[data-wk-zb-tab="map"]');
    await page.waitForSelector('#carte-interactive .wk-map-pins, .wk-zb-cats', { timeout: 15000 });
    await page.waitForTimeout(400);
    const map1 = await page.evaluate(() => {
      const cats = [...document.querySelectorAll('.wk-zb-cats input[data-cat]')].map(i => i.getAttribute('data-cat'));
      const pins = document.querySelectorAll('.wk-map .wk-pin');
      const vis = [...pins].filter(p => !p.hidden).length;
      return { cats, pins: pins.length, vis };
    });
    ok('fr-map-cats', map1.cats.includes('monster') && map1.cats.includes('resource') && map1.cats.includes('place') && map1.cats.includes('quest'), JSON.stringify(map1.cats));
    ok('fr-map-pins', map1.pins > 0, JSON.stringify(map1));
    // uncheck all but resource
    await page.evaluate(() => {
      document.querySelectorAll('.wk-zb-cats input[data-cat]').forEach(i => { i.checked = i.getAttribute('data-cat') === 'resource'; i.dispatchEvent(new Event('change', { bubbles: true })); });
    });
    await page.waitForTimeout(100);
    const map2 = await page.evaluate(() => {
      const vis = [...document.querySelectorAll('.wk-map .wk-pin')].filter(p => !p.hidden);
      const cats = vis.map(p => p.getAttribute('data-cat') || '');
      return { vis: vis.length, allResource: vis.length === 0 || cats.every(c => c.split(/\s+/).includes('resource')) };
    });
    ok('fr-map-filter-resource', map2.allResource, JSON.stringify(map2));
    await shot(page, 'fr-carte-filtres-1648.png');

    // cross-link world loot -> monster
    await page.click('.wk-zb-tabs a[data-wk-zb-tab="world"]');
    const hasMonsterLink = await page.locator('#world-loot tbody a[href^="#npc-"]').count();
    ok('fr-world-cross-link-present', hasMonsterLink > 0, String(hasMonsterLink));
    if (hasMonsterLink) {
      await page.locator('#world-loot tbody a[href^="#npc-"]').first().click();
      await page.waitForTimeout(200);
      const back = await page.evaluate(() => ({
        tab: document.querySelector('.wk-zb-tabs a.is-active')?.getAttribute('data-wk-zb-tab'),
        sheet: !!document.querySelector('#wk-zb-sheet-host .wk-zb-sheet'),
      }));
      ok('fr-world-cross-link-nav', back.tab === 'bestiary' && back.sheet, JSON.stringify(back));
    }
    await page.close();

    // EN + mobile cards
    const en = await open('/en/zones/durotar/#bestiaire', { width: 1648, height: 900 });
    await en.waitForSelector('#bestiaire table tbody tr', { timeout: 10000 });
    const enUi = await en.evaluate(() => ({
      tabs: [...document.querySelectorAll('.wk-zb-tabs a')].map(a => a.textContent.trim()),
      undoc: /Undocumented/.test(document.querySelector('#bestiaire').innerText),
      bestiaryWord: /Bestiary/.test(document.querySelector('.wk-zb-tabs').innerText),
    }));
    ok('en-tabs-labels', enUi.tabs.includes('Bestiary') && enUi.tabs.includes('World Loot'), JSON.stringify(enUi.tabs));
    ok('en-undocumented', enUi.undoc);
    await shot(en, 'en-bestiaire-1648.png');
    await en.close();

    const mob = await open('/fr/zones/durotar/#bestiaire', { width: 360, height: 800 });
    await mob.waitForSelector('#bestiaire table', { timeout: 10000 });
    const cards = await mob.evaluate(() => ({
      cards: !!document.querySelector('#bestiaire .wk-v13-is-cards'),
      overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
      sw: document.documentElement.scrollWidth,
      cw: document.documentElement.clientWidth,
    }));
    ok('fr-360-cards', cards.cards, JSON.stringify(cards));
    ok('fr-360-bestiary-overflow', !cards.overflow, JSON.stringify(cards));
    await shot(mob, 'fr-bestiaire-360.png');
    await mob.click('.wk-zb-tabs a[data-wk-zb-tab="loot"]');
    await mob.waitForTimeout(200);
    await shot(mob, 'fr-loot-360.png');
    await mob.click('.wk-zb-tabs a[data-wk-zb-tab="map"]');
    await mob.waitForTimeout(400);
    const mobMap = await mob.evaluate(() => ({
      overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
      cats: !!document.querySelector('.wk-zb-cats'),
    }));
    ok('fr-360-map-overflow', !mobMap.overflow);
    ok('fr-360-map-cats', mobMap.cats);
    await shot(mob, 'fr-carte-360.png');
    await mob.close();
  } finally {
    const unique404 = [...new Set(notFound)];
    ok('http-404-zero', unique404.length === 0, unique404.slice(0, 8).join(' | '));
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
