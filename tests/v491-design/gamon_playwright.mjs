/**
 * elite-04: click Gamon in search (FR+EN, desktop+mobile, inline+overlay)
 * and land on the World Atlas (?z=orgrimmar&m=npc:6466) with an honest card.
 * Also checks versioned JSON fetches (?v=491e07) and that the search overlay closes.
 *
 * Usage: node gamon_playwright.mjs [wikiDir] [chromePath]
 */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { chromium } from 'playwright-core';

const wiki = path.resolve(process.argv[2] || path.resolve(path.dirname(new URL(import.meta.url).pathname), '../../wiki'));
const chrome = process.argv[3] || process.env.CHROME || '/usr/bin/google-chrome';
const TOKEN = '491e07';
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

async function clickGamon(page, where) {
  const jsonReqs = [];
  page.on('request', req => {
    const u = req.url();
    if (/\.json(\?|$)/.test(u) || /catalog-v49|\/v49\//.test(u)) jsonReqs.push(u);
  });
  if (where === 'overlay') {
    await page.locator('[data-wk-search-open]').click();
  }
  const input = page.locator('#wk-search-input');
  await input.first().waitFor({ state: 'visible', timeout: 15000 });
  await input.first().fill('');
  await input.first().type('Gamon', { delay: 20 });
  const result = page.locator('.wk-cresults .wk-result').filter({ hasText: /Gamon/i }).first();
  await result.waitFor({ state: 'visible', timeout: 15000 });
  const info = await result.evaluate(el => ({
    tag: el.tagName,
    href: el.getAttribute('href') || '',
    className: el.className,
  }));
  if (info.tag !== 'A' || !info.href) {
    throw new Error(`Gamon is not a link: ${JSON.stringify(info)}`);
  }
  const before = page.url();
  await Promise.all([
    page.waitForURL(u => u.href !== before, { timeout: 15000 }).catch(() => null),
    result.click(),
  ]);
  await page.waitForTimeout(700);
  await page.waitForSelector('.wk-map-card:not([hidden])', { timeout: 15000 }).catch(() => null);
  const landing = await page.evaluate(() => {
    const overlay = document.getElementById('wk-search');
    const card = document.querySelector('.wk-map-card:not([hidden])');
    const params = new URLSearchParams(location.search);
    const zoneLink = card && [...card.querySelectorAll('a')].find(a => (a.getAttribute('href') || '').includes('orgrimmar') && (a.getAttribute('href') || '').includes('npc-6466'));
    // étape 22 : la fiche DA ne porte plus ce lien ; « Fiche de la zone : Orgrimmar » est sous la carte.
    const zoneSheet = [...document.querySelectorAll('.wk-atlas-sheet')].find(a => (a.getAttribute('href') || '').includes('orgrimmar'));
    const pinLabels = [...document.querySelectorAll('.wk-pin')].map(p => p.getAttribute('aria-label') || '');
    return {
      ok: !!(card && document.getElementById('wk-atlas-root')),
      reason: card ? '' : 'missing atlas card',
      href: location.href,
      path: location.pathname,
      z: params.get('z'),
      m: params.get('m'),
      q: params.get('q'),
      cardText: card ? card.innerText : '',
      pins: document.querySelectorAll('.wk-pin').length,
      zoneLink: zoneLink ? zoneLink.getAttribute('href') : '',
      zoneSheet: zoneSheet ? zoneSheet.getAttribute('href') : '',
      pinLabels,
      overlayHidden: overlay?.hidden ?? null,
      overlayOpenClass: document.documentElement.classList.contains('wk-search-open'),
    };
  });
  return { info, landing, jsonReqs: [...new Set(jsonReqs)] };
}

function assertVersioned(jsonReqs, names) {
  const missing = [];
  for (const name of names) {
    const hits = jsonReqs.filter(u => u.includes(name));
    if (!hits.length) { missing.push(`${name} not requested`); continue; }
    // Étape 22 : les données de recherche gardent leur propre jeton (catalogue 491e34,
    // index 491e08) ; l'intention est que chaque JSON soit versionné (?v=…).
    if (!hits.every(u => /[?&]v=[0-9a-z]+/.test(u))) {
      missing.push(`${name} unversioned: ${hits.join(', ')}`);
    }
  }
  return missing;
}

const server = await serve(wiki);
const port = server.address().port;
const origin = `http://127.0.0.1:${port}`;
const desktop = { width: 1280, height: 800 };
const mobile = { width: 390, height: 844 };
const cases = [
  { name: 'fr-inline-desktop', url: '/fr/', viewport: desktop, where: 'inline', expectPath: '/fr/guides/atlas-mondial/' },
  { name: 'en-inline-desktop', url: '/en/', viewport: desktop, where: 'inline', expectPath: '/en/guides/world-atlas/' },
  { name: 'fr-overlay-desktop', url: '/fr/encyclopedie/', viewport: desktop, where: 'overlay', expectPath: '/fr/guides/atlas-mondial/' },
  { name: 'en-overlay-desktop', url: '/en/encyclopedia/', viewport: desktop, where: 'overlay', expectPath: '/en/guides/world-atlas/' },
  { name: 'fr-inline-mobile', url: '/fr/', viewport: mobile, where: 'inline', expectPath: '/fr/guides/atlas-mondial/' },
  { name: 'en-inline-mobile', url: '/en/', viewport: mobile, where: 'inline', expectPath: '/en/guides/world-atlas/' },
];

const browser = await chromium.launch({
  executablePath: chrome,
  headless: true,
  args: ['--disable-gpu', '--no-sandbox', '--disable-dev-shm-usage'],
});

const failures = [];
for (const c of cases) {
  const context = await browser.newContext({ viewport: c.viewport, locale: c.url.startsWith('/en') ? 'en-US' : 'fr-FR' });
  const page = await context.newPage();
  try {
    await page.goto(origin + c.url, { waitUntil: 'networkidle', timeout: 45000 });
    const { info, landing, jsonReqs } = await clickGamon(page, c.where);
    const url = new URL(landing.href || 'http://invalid/');
    const problems = [];
    if (!landing.ok) problems.push(landing.reason || 'atlas card missing');
    const pathOk = url.pathname === c.expectPath || url.pathname === c.expectPath + 'index.html' || url.pathname === c.expectPath.slice(0, -1);
    if (!pathOk) problems.push(`path ${url.pathname} expected ${c.expectPath}`);
    if (landing.z !== 'orgrimmar') problems.push(`z=${landing.z}`);
    if (landing.m !== 'npc:6466') problems.push(`m=${landing.m}`);
    if (!/Gamon/i.test(landing.cardText || '')) problems.push('card missing Gamon');
    // Étape 22 : Gamon a 3 positions réelles forever-db. Soit aucun pion et texte honnête,
    // soit des pions sourcés (libellé Gamon + Position, source forever-db dans la fiche).
    const sourcedPins = landing.pins > 0 && /forever-db/.test(landing.cardText || '')
      && landing.pinLabels.every(l => /Gamon/.test(l) && /Position \d/.test(l));
    if (landing.pins && !sourcedPins) problems.push(`invented pins: ${landing.pins}`);
    const zoneOk = (landing.zoneLink && landing.zoneLink.includes('orgrimmar') && landing.zoneLink.includes('npc-6466'))
      || (landing.zoneSheet && landing.zoneSheet.includes('orgrimmar'));
    if (!zoneOk) {
      problems.push(`zone link ${landing.zoneLink || landing.zoneSheet}`);
    }
    if (landing.overlayHidden === false || landing.overlayOpenClass) problems.push('search overlay still open');
    const ver = assertVersioned(jsonReqs, ['catalog-v49.json', '/v49/ga.json']);
    // search-index / search-detail are also fetched
    ver.push(...assertVersioned(jsonReqs, ['search-index.json', 'search-detail-']));
    problems.push(...ver);
    if (problems.length) {
      failures.push(`${c.name}: ${problems.join(' | ')} href=${landing.href} info=${JSON.stringify(info)}`);
      console.log('FAIL', c.name, problems.join(' | '));
    } else {
      console.log('PASS', c.name, landing.href);
    }
  } catch (err) {
    failures.push(`${c.name}: ${err.stack || err}`);
    console.log('FAIL', c.name, String(err));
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
console.log('ALL GAMON PLAYWRIGHT CASES PASSED');
