/**
 * Positions-only package (elite-06 + forever-db): pins, search→Atlas, home isolation, Sources, veil.
 * Usage: node positions_prod_playwright.mjs [wikiDir] [chromePath] [shotDir]
 */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire('/tmp/pw-elite04/package.json');
const { chromium } = require('playwright-core');

const wiki = path.resolve(process.argv[2] || path.resolve(path.dirname(new URL(import.meta.url).pathname), '../../wiki'));
const chrome = process.argv[3] || process.env.CHROME || '/usr/bin/google-chrome';
const SHOT = process.argv[4] || process.env.SHOT_DIR || '/workspace/elite-refonte/captures-positions-prod';
fs.mkdirSync(SHOT, { recursive: true });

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
  '.gz': 'application/gzip',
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
      res.writeHead(200, { 'content-type': MIME[path.extname(file)] || 'application/octet-stream' });
      res.end(data);
    });
  });
  return new Promise(resolve => server.listen(0, '127.0.0.1', () => resolve(server)));
}

const fails = [];
const ok = (name, cond, extra = '') => {
  if (cond) console.log('OK', name, extra);
  else { console.log('FAIL', name, extra); fails.push(name + ' ' + extra); }
};

async function shot(page, name) {
  await page.screenshot({ path: path.join(SHOT, name), fullPage: false });
}

async function atlasState(page) {
  return page.evaluate(() => {
    const root = document.getElementById('wk-atlas-root');
    const pins = [...document.querySelectorAll('#wk-atlas-root .wk-pin')];
    const banner = document.querySelector('.wk-atlas-focus');
    const card = document.querySelector('.wk-map-card');
    const possible = document.querySelector('.wk-map-possible');
    return {
      href: location.href,
      isFocus: !!(root && root.classList.contains('is-focus')),
      isPossible: !!(root && root.classList.contains('is-possible')),
      pinCount: pins.length,
      pinLabels: pins.map(p => p.getAttribute('aria-label') || p.textContent).slice(0, 8),
      banner: banner && !banner.hidden ? banner.innerText.replace(/\s+/g, ' ').trim() : '',
      card: card && !card.hidden ? card.innerText.replace(/\s+/g, ' ').trim() : '',
      veil: possible ? !possible.hidden : false,
      zoomVar: root && getComputedStyle(root).getPropertyValue('--wk-atlas-zoom').trim(),
    };
  });
}

async function waitAtlas(page) {
  await page.waitForSelector('#wk-atlas-root', { timeout: 20000 });
  await page.waitForFunction(() => {
    const root = document.getElementById('wk-atlas-root');
    return root && (root.querySelector('.wk-pin') || root.querySelector('.wk-map-card:not([hidden])') || root.querySelector('.wk-atlas-msg'));
  }, null, { timeout: 20000 });
  await page.waitForTimeout(400);
}

(async () => {
  const server = await serve(wiki);
  const port = server.address().port;
  const base = `http://127.0.0.1:${port}`;
  const browser = await chromium.launch({
    executablePath: chrome,
    args: ['--no-sandbox', '--disable-dev-shm-usage'],
  });

  const runViewport = async (vp, suffix) => {
    const context = await browser.newContext({ viewport: vp, locale: 'fr-FR' });
    const page = await context.newPage();

    // --- Gamon direct ---
    const posReqs = [];
    page.on('request', req => {
      if (req.url().includes('positions-forever-491e16') || req.url().includes('positions-491e15')) posReqs.push(req.url());
    });
    await page.goto(`${base}/fr/guides/atlas-mondial/?z=orgrimmar&m=npc:6466&q=Gamon`, { waitUntil: 'networkidle' });
    await waitAtlas(page);
    let st = await atlasState(page);
    ok(`gamon-pins-${suffix}`, st.pinCount === 3, JSON.stringify(st));
    ok(`gamon-banner-${suffix}`, /forever-db \(GPL-3\.0\)/.test(st.banner) && /Gamon/.test(st.banner), st.banner);
    ok(`gamon-no-community-${suffix}`, !/estimée par la communauté|confirmé en jeu|Community-estimated/i.test(st.banner + st.card), st.banner + ' | ' + st.card);
    ok(`gamon-coords-${suffix}`, /54(?:\.0)?,\s*68/.test(st.card) || st.pinLabels.some(l => /54(?:\.0)?,\s*68/.test(l)), st.card);
    ok(`gamon-focus-${suffix}`, st.isFocus, '');
    await shot(page, `atlas-gamon-${suffix}.png`);

    // --- Swiftbite ---
    await page.goto(`${base}/fr/guides/atlas-mondial/?z=foret-d-elwynn&m=npc:100&q=Gruff%20Swiftbite`, { waitUntil: 'networkidle' });
    await waitAtlas(page);
    st = await atlasState(page);
    ok(`swiftbite-pins-${suffix}`, st.pinCount === 5, JSON.stringify(st));
    ok(`swiftbite-banner-${suffix}`, /forever-db/.test(st.banner) && /Swiftbite/.test(st.banner), st.banner);
    await shot(page, `atlas-swiftbite-${suffix}.png`);

    // --- Broken Barrel ---
    await page.goto(`${base}/fr/guides/atlas-mondial/?z=marche-de-l-ouest&m=object:36&q=Broken%20Barrel`, { waitUntil: 'networkidle' });
    await waitAtlas(page);
    st = await atlasState(page);
    ok(`barrel-pins-${suffix}`, st.pinCount === 1, JSON.stringify(st));
    ok(`barrel-coords-${suffix}`, /40(?:\.5)?,\s*47(?:\.8)?/.test(st.card + st.pinLabels.join(' ')), st.card);
    await shot(page, `atlas-broken-barrel-${suffix}.png`);

    // --- Veil still used when no coords ---
    await page.goto(`${base}/fr/guides/atlas-mondial/?z=durotar&m=npc:9999999&q=Inconnu`, { waitUntil: 'networkidle' });
    await waitAtlas(page);
    st = await atlasState(page);
    ok(`veil-undocumented-${suffix}`, st.veil || /pas documentée|non documentée|not documented/i.test(st.card), JSON.stringify(st));
    ok(`veil-no-invented-pin-${suffix}`, st.pinCount === 0, String(st.pinCount));

    // --- Home: must not fetch positions dataset ---
    const homeReqs = [];
    const onReq = req => { homeReqs.push(req.url()); };
    page.on('request', onReq);
    await page.goto(`${base}/fr/`, { waitUntil: 'networkidle' });
    await page.waitForTimeout(800);
    page.off('request', onReq);
    const leaked = homeReqs.filter(u => /positions-forever-491e16|positions-491e15/.test(u));
    ok(`home-no-positions-${suffix}`, leaked.length === 0, leaked.join(' | '));
    const hasRefonte = await page.evaluate(() => !!document.querySelector('script[src*="wk-density"], link[href*="wk-design.css?v=491e08"]'));
    ok(`home-no-refonte-${suffix}`, !hasRefonte, '');
    await shot(page, `accueil-${suffix}.png`);

    // --- Search → Atlas (Gamon + Swiftbite) ---
    const search = async (query, expectId) => {
      await page.goto(`${base}/fr/`, { waitUntil: 'networkidle' });
      await page.waitForTimeout(400);
      const opener = page.locator('[data-wk-search-open]');
      if (await opener.count() && await opener.first().isVisible()) {
        await opener.first().click();
        await page.waitForTimeout(200);
      }
      const input = page.locator('#wk-search-overlay #wk-search-input, #wk-search-input').last();
      await input.waitFor({ state: 'visible', timeout: 15000 });
      await input.click({ force: true });
      await input.fill('');
      await input.fill(query);
      await input.press(' '); // nudge input handler
      await input.press('Backspace');
      const result = page.locator('.wk-cresults a.wk-result, .wk-cresults .wk-result, .wk-dresults a.wk-result, #wk-search-results a.wk-result').filter({ hasText: new RegExp(query.split(/\s+/).pop(), 'i') }).first();
      try {
        await result.waitFor({ state: 'visible', timeout: 15000 });
      } catch (e) {
        await shot(page, `debug-search-${query.replace(/\s+/g, '-').toLowerCase()}-${suffix}.png`);
        const dump = await page.evaluate(() => document.body.innerText.slice(0, 1500));
        ok(`search-href-${query}-${suffix}`, false, 'no result visible: ' + dump.replace(/\s+/g, ' ').slice(0, 400));
        return;
      }
      // wait for possible retarget
      await page.waitForFunction((q) => {
        const links = [...document.querySelectorAll('.wk-cresults a.wk-result, .wk-dresults a.wk-result')];
        return links.some(a => a.textContent.toLowerCase().includes(q.toLowerCase()) && /atlas-mondial/.test(a.href || ''));
      }, query, { timeout: 10000 }).catch(() => null);
      const hrefs = await page.locator('.wk-cresults a.wk-result, .wk-dresults a.wk-result').filter({ hasText: new RegExp(query, 'i') }).evaluateAll(els => els.map(e => e.href));
      const atlas = hrefs.find(h => /atlas-mondial/.test(h) && h.includes(expectId));
      ok(`search-href-${query}-${suffix}`, !!atlas, hrefs.join(' || '));
      if (atlas) {
        const before = page.url();
        await Promise.all([
          page.waitForURL(u => /atlas-mondial/.test(u.href), { timeout: 15000 }),
          result.click(),
        ]).catch(async () => { await page.goto(atlas, { waitUntil: 'networkidle' }); });
        await waitAtlas(page);
        st = await atlasState(page);
        ok(`search-land-${query}-${suffix}`, st.isFocus && st.pinCount >= 1, JSON.stringify({ href: page.url(), pins: st.pinCount, banner: st.banner }));
        await shot(page, `parcours-recherche-${query.replace(/\s+/g, '-').toLowerCase()}-${suffix}.png`);
      }
    };
    await search('Gamon', '6466');
    await search('Gruff Swiftbite', '100');

    // --- Sources ---
    await page.goto(`${base}/fr/sources-et-licences/`, { waitUntil: 'domcontentloaded' });
    const src = await page.evaluate(() => ({
      robots: document.querySelector('meta[name="robots"]')?.content || '',
      title: document.title,
      hasForever: /foreverfraddons\/forever-db/.test(document.body.innerText),
      heading: [...document.querySelectorAll('h2')].map(h => h.textContent),
    }));
    ok(`sources-noindex-${suffix}`, src.robots.includes('noindex'), src.robots);
    ok(`sources-credit-${suffix}`, src.hasForever && src.heading.some(h => /Positions de l.Atlas \(forever-db\)/.test(h)), JSON.stringify(src.heading));
    await shot(page, `sources-${suffix}.png`);

    await context.close();
  };

  await runViewport({ width: 1648, height: 928 }, '1648x928');
  await runViewport({ width: 390, height: 844 }, '390x844');

  await browser.close();
  server.close();
  const report = { fails, ok: fails.length === 0, shot: SHOT };
  fs.writeFileSync(path.join(SHOT, 'report.json'), JSON.stringify(report, null, 2));
  console.log(fails.length ? 'PLAYWRIGHT FAIL ' + fails.length : 'PLAYWRIGHT OK', SHOT);
  process.exit(fails.length ? 1 : 0);
})().catch(err => { console.error(err); process.exit(2); });
