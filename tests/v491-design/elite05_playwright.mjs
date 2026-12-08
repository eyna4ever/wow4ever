/**
 * elite-05: Gamon (and related NPC) search opens the World Atlas, honours m=,
 * shows an honest card (no invented pin), keeps the site-search overlay closed,
 * and leaves NPCs without a zone off the Atlas.
 *
 * Usage: node elite05_playwright.mjs [wikiDir] [chromePath]
 */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { chromium } from 'playwright-core';

const wiki = path.resolve(process.argv[2] || path.resolve(path.dirname(new URL(import.meta.url).pathname), '../../wiki'));
const chrome = process.argv[3] || process.env.CHROME || '/usr/bin/google-chrome';
const TOKEN = '491e07';
const SHOT = process.env.ELITE05_SHOT || '/workspace/elite05-atlas-gamon-390.png';
const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.avif': 'image/avif',
  '.woff2': 'font/woff2',
  '.xml': 'application/xml; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
};

function serve(root) {
  const server = http.createServer((req, res) => {
    const u = new URL(req.url, 'http://127.0.0.1');
    let rel = decodeURIComponent(u.pathname);
    if (rel.endsWith('/')) rel += 'index.html';
    const file = path.normalize(path.join(root, rel));
    if (!file.startsWith(root)) { res.writeHead(403); res.end(); return; }
    fs.readFile(file, (err, data) => {
      if (err) { res.writeHead(err.code === 'ENOENT' ? 404 : 500); res.end(); return; }
      res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
      res.end(data);
    });
  });
  return new Promise(resolve => server.listen(0, '127.0.0.1', () => resolve(server)));
}

async function typeSearch(page, where, query) {
  if (where === 'overlay') await page.locator('[data-wk-search-open]').click();
  const input = page.locator('#wk-search-input');
  await input.first().waitFor({ state: 'visible', timeout: 15000 });
  await input.first().fill('');
  await input.first().type(query, { delay: 20 });
}

async function waitCatalogResult(page, name) {
  const result = page.locator('.wk-cresults .wk-result').filter({ hasText: new RegExp(name, 'i') }).first();
  await result.waitFor({ state: 'visible', timeout: 15000 });
  return result;
}

async function atlasState(page) {
  await page.waitForSelector('#wk-atlas-root', { timeout: 15000 });
  await page.waitForTimeout(400);
  return page.evaluate(() => {
    const overlay = document.getElementById('wk-search');
    const card = document.querySelector('.wk-map-card:not([hidden])');
    const params = new URLSearchParams(location.search);
    const zoneSel = document.getElementById('wk-atlas-zone');
    const zoneOpt = zoneSel && zoneSel.selectedOptions[0] && zoneSel.selectedOptions[0].textContent;
    return {
      href: location.href,
      path: location.pathname,
      z: params.get('z'),
      m: params.get('m'),
      q: params.get('q'),
      cardText: card ? card.innerText : '',
      cardHidden: !card,
      pins: document.querySelectorAll('.wk-pin').length,
      tiles: document.querySelectorAll('.wk-map-tiles img').length,
      zoneLink: card ? [...card.querySelectorAll('a')].map(a => a.getAttribute('href')) : [],
      // étape 22 : la fiche DA de l'Atlas ne porte plus le lien ; la « Fiche de la zone » est sous la carte.
      zoneSheetLinks: [...document.querySelectorAll('#wk-atlas-root .wk-atlas-sheet, .wk-atlas .wk-atlas-sheet')].map(a => a.getAttribute('href')),
      pinLabels: [...document.querySelectorAll('.wk-pin')].map(p => p.getAttribute('aria-label') || ''),
      overlayHidden: overlay?.hidden ?? null,
      overlayOpenClass: document.documentElement.classList.contains('wk-search-open'),
      zoneLabel: zoneOpt || '',
    };
  });
}

const server = await serve(wiki);
const port = server.address().port;
const origin = `http://127.0.0.1:${port}`;
const desktop = { width: 1280, height: 800 };
const mobile = { width: 390, height: 844 };

const gamonCases = [
  { name: 'fr-inline-desktop', url: '/fr/', viewport: desktop, where: 'inline', expectPath: '/fr/guides/atlas-mondial/' },
  { name: 'en-inline-desktop', url: '/en/', viewport: desktop, where: 'inline', expectPath: '/en/guides/world-atlas/' },
  { name: 'fr-overlay-desktop', url: '/fr/encyclopedie/', viewport: desktop, where: 'overlay', expectPath: '/fr/guides/atlas-mondial/' },
  { name: 'en-overlay-desktop', url: '/en/encyclopedia/', viewport: desktop, where: 'overlay', expectPath: '/en/guides/world-atlas/' },
  { name: 'fr-inline-mobile', url: '/fr/', viewport: mobile, where: 'inline', expectPath: '/fr/guides/atlas-mondial/', shot: true },
  { name: 'en-inline-mobile', url: '/en/', viewport: mobile, where: 'inline', expectPath: '/en/guides/world-atlas/' },
];

const browser = await chromium.launch({
  executablePath: chrome, headless: true,
  args: ['--disable-gpu', '--no-sandbox', '--disable-dev-shm-usage'],
});

const failures = [];
function fail(name, msg) { failures.push(`${name}: ${msg}`); console.log('FAIL', name, msg); }
function pass(name, extra) { console.log('PASS', name, extra || ''); }

for (const c of gamonCases) {
  const context = await browser.newContext({ viewport: c.viewport, locale: c.url.startsWith('/en') ? 'en-US' : 'fr-FR' });
  const page = await context.newPage();
  try {
    await page.goto(origin + c.url, { waitUntil: 'networkidle', timeout: 45000 });
    await typeSearch(page, c.where, 'Gamon');
    const result = await waitCatalogResult(page, 'Gamon');
    const info = await result.evaluate(el => ({ tag: el.tagName, href: el.getAttribute('href') || '', className: el.className }));
    if (info.tag !== 'A' || !info.href) throw new Error(`Gamon is not a link: ${JSON.stringify(info)}`);
    if (!/atlas-mondial|world-atlas/.test(info.href)) throw new Error(`Gamon href is not Atlas: ${info.href}`);
    const before = page.url();
    await Promise.all([
      page.waitForURL(u => u.href !== before, { timeout: 15000 }),
      result.click(),
    ]);
    const landing = await atlasState(page);
    const problems = [];
    const pathOk = landing.path === c.expectPath || landing.path === c.expectPath + 'index.html';
    if (!pathOk) problems.push(`path ${landing.path}`);
    if (landing.z !== 'orgrimmar') problems.push(`z=${landing.z}`);
    if (landing.m !== 'npc:6466') problems.push(`m=${landing.m}`);
    if (!/Gamon/i.test(landing.cardText || '')) problems.push('card missing Gamon');
    // Étape 22 : Gamon a désormais 3 positions réelles forever-db (GPL-3.0).
    // Intention conservée : aucun pion inventé — soit la carte dit honnêtement que la
    // position n'est pas documentée (0 pion), soit chaque pion et la fiche citent la source.
    const honestNoPin = /position précise|precise map position/i.test(landing.cardText || '') && !landing.pins;
    const sourcedPins = landing.pins > 0 && /forever-db/.test(landing.cardText || '')
      && /Position \d/.test(landing.cardText || '')
      && landing.pinLabels.every(l => /Gamon/.test(l) && /Position \d/.test(l));
    if (!honestNoPin && !sourcedPins) problems.push(`pins not sourced: pins=${landing.pins} card=${(landing.cardText || '').slice(0, 120)}`);
    const zoneOk = [...landing.zoneLink, ...landing.zoneSheetLinks].some(h => h && h.includes('orgrimmar'));
    if (!zoneOk) problems.push(`zone link ${JSON.stringify(landing.zoneLink)}`);
    if (landing.overlayHidden === false || landing.overlayOpenClass) problems.push('search overlay still open');
    if (!landing.tiles) problems.push('no map tiles');
    if (problems.length) fail(c.name, problems.join(' | ') + ' ' + landing.href);
    else pass(c.name, landing.href);
    if (c.shot && !problems.length) {
      const card = page.locator('.wk-map-card:not([hidden])');
      await card.scrollIntoViewIfNeeded().catch(() => {});
      // include some map above the card
      await page.evaluate(() => {
        const map = document.querySelector('.wk-map-frame, .wk-map');
        const card = document.querySelector('.wk-map-card:not([hidden])');
        if (!card) return;
        const top = (map ? map.getBoundingClientRect().top : card.getBoundingClientRect().top) + scrollY - 56;
        scrollTo(0, Math.max(0, top));
      });
      await page.waitForTimeout(300);
      fs.mkdirSync(path.dirname(SHOT), { recursive: true });
      await page.screenshot({ path: SHOT, fullPage: false });
      console.log('SHOT', SHOT);
    }
  } catch (err) {
    fail(c.name, err.stack || String(err));
  } finally {
    await context.close();
  }
}

// Direct Atlas URL: ?q= must not reopen the site search overlay.
{
  const name = 'fr-direct-q-no-overlay';
  const context = await browser.newContext({ viewport: mobile, locale: 'fr-FR' });
  const page = await context.newPage();
  try {
    await page.goto(origin + '/fr/guides/atlas-mondial/?z=orgrimmar&m=npc:6466&q=Gamon', { waitUntil: 'networkidle', timeout: 45000 });
    const landing = await atlasState(page);
    const problems = [];
    if (landing.overlayHidden === false || landing.overlayOpenClass) problems.push('overlay opened from ?q=');
    if (landing.z !== 'orgrimmar' || landing.m !== 'npc:6466') problems.push(`params z=${landing.z} m=${landing.m}`);
    if (!/Gamon/i.test(landing.cardText || '')) problems.push('card missing Gamon');
    const honestNoPin = /position précise|precise map position/i.test(landing.cardText || '') && !landing.pins;
    const sourcedPins = landing.pins > 0 && /forever-db/.test(landing.cardText || '')
      && landing.pinLabels.every(l => /Position \d/.test(l));
    if (!honestNoPin && !sourcedPins) problems.push(`pins not sourced: pins=${landing.pins}`);
    if (problems.length) fail(name, problems.join(' | '));
    else pass(name, landing.href);
  } catch (err) {
    fail(name, err.stack || String(err));
  } finally {
    await context.close();
  }
}

// NPC without a zone (was an empty Atlas href): non-clickable, no Durotar.
{
  const name = 'fr-admiral-lemora-nolink';
  const context = await browser.newContext({ viewport: desktop, locale: 'fr-FR' });
  const page = await context.newPage();
  try {
    await page.goto(origin + '/fr/', { waitUntil: 'networkidle', timeout: 45000 });
    await typeSearch(page, 'inline', 'Admiral Lemora');
    const result = await waitCatalogResult(page, 'Admiral Lemora');
    const info = await result.evaluate(el => ({
      tag: el.tagName, href: el.getAttribute('href') || '', className: el.className, text: el.innerText,
    }));
    const problems = [];
    if (info.tag === 'A' || info.href) problems.push(`unexpected link ${info.tag} ${info.href}`);
    if (!/is-nolink/.test(info.className)) problems.push('missing is-nolink');
    if (!/position non documentée/i.test(info.text)) problems.push('missing undocumented label');
    if (/atlas-mondial|world-atlas|durotar/i.test(info.href + info.text)) problems.push('still points at Atlas/Durotar');
    if (problems.length) fail(name, problems.join(' | ') + ' ' + JSON.stringify(info));
    else pass(name);
  } catch (err) {
    fail(name, err.stack || String(err));
  } finally {
    await context.close();
  }
}

// NPC without a zone but with a creature sheet: keep that page, not the Atlas.
{
  const name = 'fr-eranikus-creature-sheet';
  const context = await browser.newContext({ viewport: desktop, locale: 'fr-FR' });
  const page = await context.newPage();
  try {
    await page.goto(origin + '/fr/', { waitUntil: 'networkidle', timeout: 45000 });
    await typeSearch(page, 'inline', 'Shade of Eranikus');
    const result = await waitCatalogResult(page, 'Shade of Eranikus');
    const info = await result.evaluate(el => ({ tag: el.tagName, href: el.getAttribute('href') || '' }));
    const problems = [];
    if (info.tag !== 'A') problems.push('not a link');
    if (!/creatures\/shade-of-eranikus-5709/.test(info.href)) problems.push(`href ${info.href}`);
    if (/atlas-mondial|world-atlas/.test(info.href)) problems.push('unexpected Atlas href');
    if (problems.length) fail(name, problems.join(' | '));
    else pass(name, info.href);
  } catch (err) {
    fail(name, err.stack || String(err));
  } finally {
    await context.close();
  }
}

// Fixture: a confirmed pin (intercepted chunk only — not written to the wiki) is focused via m=.
{
  const name = 'fr-confirmed-pin-fixture';
  const context = await browser.newContext({ viewport: desktop, locale: 'fr-FR' });
  const page = await context.newPage();
  try {
    await page.route('**/assets/atlas/zones/1454.json**', async route => {
      const res = await route.fetch();
      const data = await res.json();
      data.markers = (data.markers || []).concat([{
        id: 'npc:elite05-fixture',
        category: 'npc',
        status: 'confirmed',
        name: { fr: 'Fixture Elite-05', en: 'Elite-05 Fixture' },
        locations: [{ map: 1454, x: 52.5, y: 47.5, status: 'confirmed' }],
      }]);
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify(data),
      });
    });
    // Étape 22 : les positions publiées viennent de assets/atlas/positions-forever-491e16/
    // (forever-db) ; la fixture est injectée aussi dans cette source (rien n'est écrit dans le wiki).
    await page.route('**/assets/atlas/positions-forever-491e16/index.json**', async route => {
      const res = await route.fetch();
      const data = await res.json();
      data.entities = data.entities || {};
      data.entities['npc:elite05-fixture'] = [1454];
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(data) });
    });
    await page.route('**/assets/atlas/positions-forever-491e16/1454.json**', async route => {
      const res = await route.fetch();
      const data = await res.json();
      data.entities = data.entities || {};
      data.entities['npc:elite05-fixture'] = {
        id: 'npc:elite05-fixture', kind: 'npc', category: 'npc',
        name: { fr: 'Fixture Elite-05', en: 'Elite-05 Fixture' },
        source: 'forever-db',
        locations: [{ map: 1454, zone: 'orgrimmar', x: 52.5, y: 47.5, source: 'forever-db' }],
        maps: [1454],
      };
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(data) });
    });
    await page.goto(origin + '/fr/guides/atlas-mondial/?z=orgrimmar&m=npc:elite05-fixture&q=Fixture%20Elite-05', { waitUntil: 'networkidle', timeout: 45000 });
    const landing = await atlasState(page);
    const problems = [];
    if (landing.m !== 'npc:elite05-fixture') problems.push(`m=${landing.m}`);
    if (landing.cardHidden) problems.push('card hidden');
    if (!/52\.5/.test(landing.cardText || '') || !/47\.5/.test(landing.cardText || '')) problems.push(`coords missing in ${landing.cardText}`);
    if (landing.pins < 1) problems.push('expected a public confirmed pin');
    if (landing.overlayHidden === false) problems.push('overlay open');
    if (problems.length) fail(name, problems.join(' | '));
    else pass(name, `pins=${landing.pins}`);
  } catch (err) {
    fail(name, err.stack || String(err));
  } finally {
    await context.close();
  }
}

await browser.close();
server.close();
if (failures.length) {
  console.error(`\n${failures.length} failure(s):\n` + failures.join('\n'));
  process.exit(1);
}
console.log('ALL ELITE05 PLAYWRIGHT CASES PASSED');
