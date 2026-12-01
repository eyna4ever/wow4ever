/** Étape 13e : carte sans bande noire, lieux compacts, méta enrichie. Captures locales uniquement. */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire('/tmp/pw-elite04/package.json');
const { chromium } = require('playwright-core');

const repo = path.resolve(process.argv[2] || path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..'));
const wiki = path.join(repo, 'wiki');
const chrome = process.argv[3] || process.env.CHROME || '/usr/bin/google-chrome';
const SHOT = process.argv[4] || '/workspace/elite-refonte/captures-etape13e';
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
  return new Promise(r => server.listen(0, '127.0.0.1', () => r(server)));
}

const fails = [];
const ok = (n, c, e='') => {
  console.log((c ? 'OK ' : 'FAIL ') + n + (e ? ' ' + e : ''));
  if (!c) fails.push(n + ' ' + e);
};
async function shot(page, name) {
  await page.screenshot({ path: path.join(SHOT, name), fullPage: false });
}
async function waitNav(page) {
  await page.waitForFunction(() => document.documentElement.classList.contains('wk-v13') && document.querySelector('.wk-v13-cats'), { timeout: 15000 });
}
async function waitMapReady(page) {
  await page.waitForFunction(() => {
    const frame = document.querySelector('.wk-v13-fiche-band .wk-map-frame') || document.querySelector('.wk-v13-fiche-band .wk-map .leaflet-container');
    if (!frame) return true;
    const imgs = [...frame.querySelectorAll('img')];
    return imgs.length === 0 || imgs.every((i) => i.complete && i.naturalWidth > 0);
  }, { timeout: 15000 }).catch(() => null);
  await page.waitForTimeout(450);
}

function measures() {
  const header = document.querySelector('header.wk-header');
  const bar = header?.querySelector('.wk-bar');
  const searchOpen = document.querySelector('.wk-v13-search .wk-search-open, header [data-wk-search-open]');
  const lang = document.querySelector('header .wk-lang');
  const burger = document.querySelector('#wk-menu-toggle');
  const densityTop = document.querySelector('main#main-content > .wk-ds-density, .v39-main > .wk-ds-density');
  const densitySlot = document.querySelector('.wk-v13-density-slot');
  const card = document.querySelector('.wk-v13-card');
  const frame = document.querySelector('.wk-v13-fiche-band .wk-map-frame') || document.querySelector('.wk-v13-fiche-band .wk-map .leaflet-container');
  const lieux = document.querySelector('.wk-v13-lieux');
  const fly = document.getElementById('wk-v13-flyout');
  const flyBox = fly?.getBoundingClientRect();
  const flyStyle = fly ? getComputedStyle(fly) : null;
  const flyVisible = !!(fly && !fly.hidden && flyStyle.display !== 'none' && flyStyle.visibility !== 'hidden' && flyBox && flyBox.height > 2 && flyBox.width > 2);
  const legend = document.querySelector('details.wk-v13-map-legend');
  const items = [...document.querySelectorAll('#wk-nav > .wk-menu > li, .wk-v13-cats > li')];
  const first = items[0]?.getBoundingClientRect();
  const last = items.at(-1)?.getBoundingClientRect();
  const menuMid = (first && last) ? (first.left + last.right) / 2 : null;
  const vh = window.innerHeight;
  const cardBox = card?.getBoundingClientRect();
  const factRows = [...(card?.querySelectorAll('.wk-key-rows li') || [])];
  const unsourcedFact = factRows.some((li) => /Faction principale|Main faction|Niveau conseillé|Recommended level|Capitale|Capital|Localité principale|Main settlement/i.test(li.innerText) && !li.getAttribute('data-wk-source'));
  const outreterre = /Outreterre|\bOutland\b/i.test(document.body.innerText);
  const fr = frame?.getBoundingClientRect();
  const tiles = frame?.querySelector('.wk-map-tiles, .wk-map-scene, .wk-g4-std, .leaflet-pane, canvas') || frame?.querySelector('img');
  const tr = tiles?.getBoundingClientRect();
  const gapBottom = (fr && tr) ? (fr.bottom - tr.bottom) : null;
  const gapTop = (fr && tr) ? (tr.top - fr.top) : null;
  const visiblePlaces = lieux ? lieux.querySelectorAll(':scope > ul > li').length : 0;
  const hasMore = !!(lieux && lieux.querySelector('details.wk-v13-lieux-more'));
  const firstPlaces = [...(lieux?.querySelectorAll(':scope > ul > li') || [])].slice(0, 6).map((li) => li.innerText.replace(/\s+/g,' ').trim()).join(' | ');
  return {
    overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
    scrollWidth: document.documentElement.scrollWidth,
    clientWidth: document.documentElement.clientWidth,
    barWidth: bar ? Math.round(bar.getBoundingClientRect().width) : 0,
    searchW: searchOpen ? Math.round(searchOpen.getBoundingClientRect().width) : 0,
    searchH: searchOpen ? Math.round(searchOpen.getBoundingClientRect().height) : 0,
    langW: lang ? Math.round(lang.getBoundingClientRect().width) : 0,
    langVisible: !!(lang && lang.getBoundingClientRect().width > 8 && lang.getBoundingClientRect().bottom > 0),
    burgerH: burger ? Math.round(burger.getBoundingClientRect().height) : 0,
    wordmark: (document.querySelector('.wk-wordmark')?.innerText || '').replace(/\s+/g,' ').trim(),
    wordmarkClipped: (() => {
      const el = document.querySelector('.wk-wordmark');
      if (!el) return false;
      return el.scrollWidth > el.clientWidth + 1;
    })(),
    densityAtTop: !!(densityTop && getComputedStyle(densityTop).display !== 'none' && densityTop.getBoundingClientRect().height > 0 && densityTop.getBoundingClientRect().top < 160),
    densityInFooter: !!(densitySlot && densitySlot.querySelector('[data-wk-density-switch]')),
    cardInView: !!(cardBox && cardBox.top < vh && cardBox.bottom > 0 && cardBox.height > 20),
    cardTop: cardBox ? Math.round(cardBox.top) : null,
    mapH: fr ? Math.round(fr.height) : 0,
    mapW: fr ? Math.round(fr.width) : 0,
    tilesH: tr ? Math.round(tr.height) : 0,
    gapBottom: gapBottom == null ? null : Math.round(gapBottom * 10) / 10,
    gapTop: gapTop == null ? null : Math.round(gapTop * 10) / 10,
    mapFillOk: !!(fr && tr && gapBottom <= 2 && gapTop <= 2 && tr.height >= fr.height - 2),
    mapAspect: fr && fr.height ? Math.round((fr.width / fr.height) * 1000) / 1000 : null,
    lieux: !!lieux,
    visiblePlaces,
    hasMore,
    firstPlaces,
    invented: unsourcedFact,
    hasFaction: factRows.some((li) => /Faction principale|Main faction/i.test(li.innerText)),
    hasLevel: factRows.some((li) => /Niveau conseillé|Recommended level/i.test(li.innerText)),
    hasCapital: factRows.some((li) => /Capitale|Capital/i.test(li.innerText)),
    hasHub: factRows.some((li) => /Localité principale|Main settlement/i.test(li.innerText)),
    crumbs: (document.querySelector('.v2-crumbs')?.innerText || '').replace(/\s+/g,' ').trim(),
    lieuxText: (lieux?.innerText || '').replace(/\s+/g,' ').trim().slice(0, 500),
    outreterre,
    cardText: card ? card.innerText.replace(/\s+/g,' ').trim().slice(0, 400) : '',
    flyVisible,
    flyHiddenAttr: !!(fly && fly.hidden),
    mapLegend: !!legend,
    mapLegendOpen: !!(legend && legend.open),
    catsMid: menuMid != null ? Math.round(menuMid) : null,
    catsCentered: menuMid != null ? Math.abs(menuMid - window.innerWidth / 2) <= 48 : false,
  };
}

(async () => {
  const server = await serve(wiki);
  const base = 'http://127.0.0.1:' + server.address().port;
  fs.writeFileSync(path.join(SHOT, 'preview-url.txt'),
    base + '\ncmd: python3 -m http.server 8080 --bind 127.0.0.1 --directory /workspace/wow4ever-elite-09/wiki\n');
  console.log('PREVIEW', base);
  const browser = await chromium.launch({ executablePath: chrome, args: ['--no-sandbox', '--disable-dev-shm-usage'] });

  {
    const ctx = await browser.newContext({ viewport: { width: 1648, height: 928 }, locale: 'fr-FR' });
    const page = await ctx.newPage();
    await page.goto(base + '/fr/zones/durotar/', { waitUntil: 'domcontentloaded' });
    await waitNav(page);
    await page.waitForFunction(() => /Monde|World/.test(document.querySelector('.v2-crumbs')?.innerText || '') && document.querySelector('.wk-v13-card [data-wk-source]'), { timeout: 10000 });
    await waitMapReady(page);
    const st = await page.evaluate(measures);
    ok('durotar-pc-no-hscroll', !st.overflow, JSON.stringify({ sw: st.scrollWidth, cw: st.clientWidth }));
    ok('durotar-pc-density-moved', st.densityInFooter && !st.densityAtTop, JSON.stringify({ footer: st.densityInFooter, top: st.densityAtTop }));
    ok('durotar-pc-card-first-screen', st.cardInView, 'top=' + st.cardTop + ' ' + st.cardText);
    ok('durotar-pc-sourced-fields', st.hasFaction && st.hasLevel && st.hasCapital && !st.invented, st.cardText);
    ok('durotar-pc-crumbs-monde', /Accueil.*Monde.*Kalimdor.*Durotar/i.test(st.crumbs), st.crumbs);
    ok('durotar-pc-map-fill', st.mapFillOk, JSON.stringify({ h: st.mapH, w: st.mapW, tilesH: st.tilesH, gapB: st.gapBottom, gapT: st.gapTop, aspect: st.mapAspect }));
    ok('durotar-pc-lieux-compact', st.lieux && st.visiblePlaces <= 6 && st.hasMore && /Orgrimmar/i.test(st.firstPlaces), JSON.stringify({ n: st.visiblePlaces, more: st.hasMore, first: st.firstPlaces }));
    ok('durotar-pc-lieux-order', /Orgrimmar/.test(st.firstPlaces) && /Tranchecolline|Sen.jin/.test(st.firstPlaces), st.firstPlaces);
    ok('durotar-pc-no-outreterre', !st.outreterre, '');
    ok('durotar-pc-no-flyout-vestige', !st.flyVisible && st.flyHiddenAttr, JSON.stringify({ vis: st.flyVisible, hidden: st.flyHiddenAttr }));
    ok('durotar-pc-map-legend-collapsed', st.mapLegend && !st.mapLegendOpen, JSON.stringify({ legend: st.mapLegend, open: st.mapLegendOpen }));
    ok('durotar-pc-cats-centered', st.catsCentered, 'mid=' + st.catsMid);
    await shot(page, 'durotar-fr-pc-1648x928.png');
    await ctx.close();
  }

  for (const [name, url, loc, expect] of [
    ['elwynn-fr-pc-1648x928', '/fr/zones/foret-d-elwynn/', 'fr-FR', {faction:true, capital:true, crumbs:/Monde.*Royaumes/, text:/Hurlevent|Comté-de-l/}],
    ['elwynn-en-pc-1648x928', '/en/zones/elwynn-forest/', 'en-US', {faction:true, capital:true, crumbs:/World.*Eastern Kingdoms/, text:/Stormwind|Goldshire/}],
    ['teldrassil-fr-pc-1648x928', '/fr/zones/teldrassil/', 'fr-FR', {faction:true, capital:true, crumbs:/Monde.*Kalimdor/, text:/Darnassus/}],
    ['orneval-fr-pc-1648x928', '/fr/zones/orneval/', 'fr-FR', {faction:true, capital:false, hub:true, crumbs:/Monde.*Kalimdor/, text:/Contestée|Astranaar/}],
    ['shen-dralas-fr-pc-1648x928', '/fr/zones/shen-dralas/', 'fr-FR', {faction:false, capital:false, crumbs:/Monde/}],
  ]) {
    const ctx = await browser.newContext({ viewport: { width: 1648, height: 928 }, locale: loc });
    const page = await ctx.newPage();
    await page.goto(base + url, { waitUntil: 'domcontentloaded' });
    await waitNav(page);
    await page.waitForFunction(() => /Monde|World/.test(document.querySelector('.v2-crumbs')?.innerText || ''), { timeout: 10000 });
    await waitMapReady(page);
    const st = await page.evaluate(measures);
    ok(name + '-http-chrome', !st.overflow && !st.outreterre && !st.invented && !st.flyVisible, JSON.stringify({ crumbs: st.crumbs, card: st.cardText, overflow: st.overflow }));
    ok(name + '-faction', st.hasFaction === expect.faction, 'faction=' + st.hasFaction + ' ' + st.cardText);
    ok(name + '-capital', st.hasCapital === expect.capital, 'capital=' + st.hasCapital + ' hub=' + st.hasHub);
    if (expect.hub) ok(name + '-hub', st.hasHub === true, st.cardText);
    ok(name + '-crumbs', expect.crumbs.test(st.crumbs), st.crumbs);
    if (expect.text) ok(name + '-new-data', expect.text.test(st.cardText + ' ' + st.lieuxText), st.cardText);
    if (st.mapH) ok(name + '-map-fill', st.mapFillOk, JSON.stringify({ h: st.mapH, tilesH: st.tilesH, gapB: st.gapBottom }));
    if (st.lieux) ok(name + '-lieux-compact', st.visiblePlaces <= 6, 'n=' + st.visiblePlaces);
    await shot(page, name + '.png');
    await ctx.close();
  }

  for (const [name, url, loc] of [
    ['accueil-fr-pc-1648x928', '/fr/', 'fr-FR'],
    ['durotar-en-pc-1648x928', '/en/zones/durotar/', 'en-US'],
    ['pnj-fr-pc-1648x928', '/fr/creatures/hogger-448/', 'fr-FR'],
    ['objet-fr-pc-1648x928', '/fr/objets/', 'fr-FR'],
    ['ency-fr-pc-1648x928', '/fr/encyclopedie/', 'fr-FR'],
  ]) {
    const ctx = await browser.newContext({ viewport: { width: 1648, height: 928 }, locale: loc });
    const page = await ctx.newPage();
    const resp = await page.goto(base + url, { waitUntil: 'domcontentloaded' });
    ok(name + '-http', resp && resp.ok(), String(resp && resp.status()));
    await waitNav(page);
    if (/\/zones\//.test(url)) await waitMapReady(page);
    const st = await page.evaluate(measures);
    ok(name + '-chrome', !st.overflow && !st.densityAtTop && !st.outreterre && !st.flyVisible, JSON.stringify({ overflow: st.overflow, densTop: st.densityAtTop, fly: st.flyVisible }));
    if (name.startsWith('accueil') || name.startsWith('pnj') || name.startsWith('objet')) {
      ok(name + '-cats-centered', st.catsCentered, 'mid=' + st.catsMid);
    }
    await shot(page, name + '.png');
    await ctx.close();
  }

  for (const [name, url, loc] of [
    ['accueil-fr-mobile-390x844', '/fr/', 'fr-FR'],
    ['durotar-fr-mobile-390x844', '/fr/zones/durotar/', 'fr-FR'],
    ['accueil-en-mobile-390x844', '/en/', 'en-US'],
    ['durotar-en-mobile-390x844', '/en/zones/durotar/', 'en-US'],
    ['pnj-fr-mobile-390x844', '/fr/creatures/hogger-448/', 'fr-FR'],
    ['elwynn-fr-mobile-390x844', '/fr/zones/foret-d-elwynn/', 'fr-FR'],
    ['orneval-fr-mobile-390x844', '/fr/zones/orneval/', 'fr-FR'],
    ['teldrassil-fr-mobile-390x844', '/fr/zones/teldrassil/', 'fr-FR'],
    ['shen-dralas-fr-mobile-390x844', '/fr/zones/shen-dralas/', 'fr-FR'],
  ]) {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, locale: loc, isMobile: true, hasTouch: true });
    const page = await ctx.newPage();
    await page.goto(base + url, { waitUntil: 'domcontentloaded' });
    await waitNav(page);
    if (/\/zones\/[a-z0-9-]+/.test(url)) {
      await page.waitForFunction(() => /Monde|World/.test(document.querySelector('.v2-crumbs')?.innerText || ''), { timeout: 10000 });
      await waitMapReady(page);
    } else {
      await page.waitForTimeout(300);
    }
    const st = await page.evaluate(measures);
    ok(name + '-no-hscroll', !st.overflow && st.scrollWidth === 390, JSON.stringify({ sw: st.scrollWidth, cw: st.clientWidth, searchW: st.searchW }));
    ok(name + '-search-44', st.searchW <= 48 && st.searchH >= 44, 'search=' + st.searchW + 'x' + st.searchH);
    ok(name + '-lang-visible', st.langVisible, 'langW=' + st.langW);
    ok(name + '-burger-44', st.burgerH >= 44, 'burgerH=' + st.burgerH);
    ok(name + '-density-not-top', !st.densityAtTop, '');
    ok(name + '-no-outreterre', !st.outreterre, '');
    ok(name + '-no-flyout-vestige', !st.flyVisible, JSON.stringify({ vis: st.flyVisible, hidden: st.flyHiddenAttr }));
    if (/\/zones\//.test(url) && st.mapH) {
      ok(name + '-map-fill', st.mapFillOk, JSON.stringify({ h: st.mapH, w: st.mapW, tilesH: st.tilesH, gapB: st.gapBottom, gapT: st.gapTop, aspect: st.mapAspect }));
    }
    if (name.includes('durotar')) {
      ok(name + '-lieux-compact', st.visiblePlaces <= 6 && st.hasMore, 'n=' + st.visiblePlaces);
    }
    await shot(page, name + '.png');
    await ctx.close();
  }

  for (const w of [360, 430, 768, 1024]) {
    const h = w < 600 ? 800 : (w < 900 ? 1024 : 768);
    const ctx = await browser.newContext({ viewport: { width: w, height: h }, locale: 'fr-FR', isMobile: w < 900, hasTouch: w < 900 });
    const page = await ctx.newPage();
    await page.goto(base + '/fr/zones/durotar/', { waitUntil: 'domcontentloaded' });
    await waitNav(page);
    await page.waitForFunction(() => document.querySelector('.wk-v13-fiche-band .wk-map-frame, .wk-v13-fiche-band .wk-map'), { timeout: 10000 });
    await waitMapReady(page);
    const st = await page.evaluate(measures);
    if (w <= 430) ok('durotar-' + w + '-scrollWidth', !st.overflow && st.scrollWidth === w, JSON.stringify({ sw: st.scrollWidth, cw: st.clientWidth }));
    else ok('durotar-' + w + '-no-hscroll', !st.overflow, JSON.stringify({ sw: st.scrollWidth, cw: st.clientWidth }));
    ok('durotar-' + w + '-map-fill', st.mapFillOk, JSON.stringify({ h: st.mapH, w: st.mapW, tilesH: st.tilesH, gapB: st.gapBottom, gapT: st.gapTop, aspect: st.mapAspect }));
    if (w === 1024) ok('durotar-1024-map-wide', st.mapW >= 480, 'mapW=' + st.mapW);
    if (w === 360) ok('durotar-360-wordmark', /WOWKIPEDIA/i.test(st.wordmark) && !st.wordmarkClipped, JSON.stringify({ t: st.wordmark, clipped: st.wordmarkClipped }));
    await shot(page, 'durotar-fr-w' + w + '.png');
    await ctx.close();
  }

  for (const [name, url] of [
    ['accueil-fr-4k-3840x2160', '/fr/'],
    ['durotar-fr-4k-3840x2160', '/fr/zones/durotar/'],
    ['elwynn-fr-4k-3840x2160', '/fr/zones/elwynn-forest/'.replace('elwynn-forest','foret-d-elwynn')],
    ['ency-fr-4k-3840x2160', '/fr/encyclopedie/'],
  ]) {
    const ctx = await browser.newContext({ viewport: { width: 3840, height: 2160 }, locale: 'fr-FR' });
    const page = await ctx.newPage();
    await page.goto(base + url, { waitUntil: 'domcontentloaded' });
    await waitNav(page);
    if (/\/zones\//.test(url)) await waitMapReady(page);
    const st = await page.evaluate(measures);
    ok(name + '-ok', !st.overflow && !st.outreterre && !st.flyVisible, JSON.stringify({ overflow: st.overflow, mapH: st.mapH, fill: st.mapFillOk, fly: st.flyVisible }));
    if (st.mapH) ok(name + '-map-fill', st.mapFillOk, JSON.stringify({ h: st.mapH, tilesH: st.tilesH, gapB: st.gapBottom }));
    await shot(page, name + '.png');
    await ctx.close();
  }

  {
    const ctx = await browser.newContext({ viewport: { width: 1648, height: 928 }, locale: 'fr-FR' });
    const page = await ctx.newPage();
    await page.goto(base + '/fr/', { waitUntil: 'domcontentloaded' });
    await waitNav(page);
    await page.locator('header [data-wk-search-open], .wk-v13-search [data-wk-search-open]').first().click({ force: true });
    const input = page.locator('#wk-search-input');
    await input.waitFor({ state: 'visible', timeout: 8000 });
    await input.fill('');
    await input.type('Gamon', { delay: 30 });
    await page.waitForTimeout(1000);
    const atlas = page.locator('a.wk-result[href*="atlas"], .wk-cresults a[href*="atlas"], .wk-dlist a[href*="atlas"]').first();
    const any = await page.locator('.wk-result, .wk-cresults a').count();
    ok('search-gamon-results', any > 0, 'n=' + any);
    await shot(page, 'accueil-pc-recherche-gamon-1648x928.png');
    if (await atlas.count()) {
      await Promise.all([
        page.waitForNavigation({ waitUntil: 'domcontentloaded', timeout: 15000 }).catch(() => null),
        atlas.click({ force: true }),
      ]);
      ok('search-gamon-atlas', /atlas/i.test(page.url()), page.url());
      await shot(page, 'atlas-pc-apres-recherche-gamon-1648x928.png');
    } else ok('search-gamon-atlas', false, 'no atlas href');
    await ctx.close();
  }

  await browser.close();
  server.close();
  console.log('SHOTDIR', SHOT);
  if (fails.length) {
    console.log('FAILURES', fails.length);
    fails.forEach(f => console.log(' -', f));
    process.exitCode = 1;
  } else console.log('ALL_OK');
})().catch((err) => { console.error(err); process.exit(1); });
