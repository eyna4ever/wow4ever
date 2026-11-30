/**
 * elite-04: click Gamon in search (FR+EN, desktop+mobile, inline+overlay)
 * and land on Orgrimmar with #npc-6466 visible. Also checks versioned JSON
 * fetches and that a same-page overlay click closes the overlay.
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
const TOKEN = '491e05';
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
  const landing = await page.evaluate(() => {
    const el = document.getElementById('npc-6466');
    const overlay = document.getElementById('wk-search');
    if (!el) return { ok: false, reason: 'missing #npc-6466', href: location.href };
    const rect = el.getBoundingClientRect();
    const detailsClosed = [];
    for (let n = el; n; n = n.parentElement) {
      if (n.tagName === 'DETAILS' && !n.open) detailsClosed.push(n.id || n.className);
    }
    const inViewport = rect.top < innerHeight && rect.bottom > 0 && rect.left < innerWidth && rect.right > 0;
    const cs = getComputedStyle(el);
    const visible = cs.display !== 'none' && cs.visibility !== 'hidden' && Number(cs.opacity) !== 0;
    return {
      ok: true,
      href: location.href,
      hash: location.hash,
      inViewport,
      visible,
      hasWkHit: el.classList.contains('wk-hit'),
      detailsClosed,
      overlayHidden: overlay?.hidden ?? null,
      overlayOpenClass: document.documentElement.classList.contains('wk-search-open'),
      text: el.textContent.trim(),
    };
  });
  return { info, landing, jsonReqs: [...new Set(jsonReqs)] };
}

function assertVersioned(jsonReqs, names) {
  const missing = [];
  for (const name of names) {
    const hits = jsonReqs.filter(u => u.includes(name));
    if (!hits.length) { missing.push(`${name} not requested`); continue; }
    if (!hits.every(u => u.includes(`v=${TOKEN}`) || u.includes(`?v=${TOKEN}`) || u.includes(`&v=${TOKEN}`))) {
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
  { name: 'fr-inline-desktop', url: '/fr/', viewport: desktop, where: 'inline', expectPath: '/fr/zones/orgrimmar/' },
  { name: 'en-inline-desktop', url: '/en/', viewport: desktop, where: 'inline', expectPath: '/en/zones/orgrimmar/' },
  { name: 'fr-overlay-desktop', url: '/fr/encyclopedie/', viewport: desktop, where: 'overlay', expectPath: '/fr/zones/orgrimmar/' },
  { name: 'en-overlay-desktop', url: '/en/encyclopedia/', viewport: desktop, where: 'overlay', expectPath: '/en/zones/orgrimmar/' },
  { name: 'fr-inline-mobile', url: '/fr/', viewport: mobile, where: 'inline', expectPath: '/fr/zones/orgrimmar/' },
  { name: 'en-inline-mobile', url: '/en/', viewport: mobile, where: 'inline', expectPath: '/en/zones/orgrimmar/' },
  { name: 'fr-orgrimmar-overlay', url: '/fr/zones/orgrimmar/', viewport: desktop, where: 'overlay', expectPath: '/fr/zones/orgrimmar/', samePage: true },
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
    if (!landing.ok) problems.push(landing.reason);
    if (!url.pathname.endsWith(c.expectPath) && url.pathname !== c.expectPath && url.pathname !== c.expectPath + 'index.html') {
      // accept trailing index.html
      if (!(url.pathname === c.expectPath + 'index.html' || url.pathname === c.expectPath.slice(0, -1))) {
        problems.push(`path ${url.pathname} expected ${c.expectPath}`);
      }
    }
    if (url.hash !== '#npc-6466') problems.push(`hash ${url.hash}`);
    if (!landing.inViewport) problems.push('target not in viewport');
    if (!landing.visible) problems.push('target not visible');
    if (landing.detailsClosed && landing.detailsClosed.length) problems.push(`closed details: ${landing.detailsClosed}`);
    if (c.samePage) {
      if (landing.overlayHidden === false || landing.overlayOpenClass) problems.push('overlay still open on same-page click');
    }
    if (!landing.hasWkHit) problems.push('missing wk-hit');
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
