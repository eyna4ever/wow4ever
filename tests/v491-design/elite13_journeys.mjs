/** Étape 13 : chrome de nav compact, rail, clavier. Captures locales uniquement. */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire('/tmp/pw-elite04/package.json');
const { chromium } = require('playwright-core');

const repo = path.resolve(process.argv[2] || path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..'));
const wiki = path.join(repo, 'wiki');
const chrome = process.argv[3] || process.env.CHROME || '/usr/bin/google-chrome';
const SHOT = process.argv[4] || '/workspace/elite-refonte/captures-etape13';
fs.mkdirSync(SHOT, { recursive: true });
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

async function inspect(page) {
  return page.evaluate(() => {
    const cats = [...document.querySelectorAll('.wk-v13-cats .wk-item')].map(li => ({
      label: li.querySelector('.wk-top span')?.textContent.trim(),
      current: li.classList.contains('is-current') || li.classList.contains('is-active'),
    }));
    const armory = document.querySelector('.wk-v13-armory');
    const rail = document.querySelector('.wk-v13-rail');
    const search = document.querySelector('.wk-v13-search');
    const overflow = document.documentElement.scrollWidth > document.documentElement.clientWidth + 2;
    const outreterre = /Outreterre|Outland/.test(document.body.innerText);
    return {
      v13: document.documentElement.classList.contains('wk-v13'),
      cats: cats.map(c => c.label),
      catCount: cats.length,
      mondeActive: cats.some(c => c.current && /Monde|World/.test(c.label)),
      armoryDisabled: !!(armory && armory.disabled),
      armoryLabel: armory?.textContent.replace(/\s+/g,' ').trim() || '',
      rail: !!rail,
      railWidth: rail ? Math.round(rail.getBoundingClientRect().width) : 0,
      search: !!search,
      overflow,
      outreterre,
      flyoutHidden: document.querySelector('.wk-v13-flyout')?.hidden !== false,
      lieux: !!document.querySelector('.wk-v13-lieux'),
      card: !!document.querySelector('.wk-v13-card'),
      hero: !!document.querySelector('.wk-v13-fiche-hero'),
      footer: /Site indépendant et non officiel de Blizzard Entertainment/.test(document.body.innerText) || !!document.querySelector('footer, .v2-footer'),
      lang: document.querySelector('[data-wk-header]')?.dataset.lang || '',
    };
  });
}

async function openSearch(page) {
  const toggle = page.locator('header [data-wk-search-open], .wk-v13-search [data-wk-search-open]').first();
  await toggle.click({ force: true });
  const after = page.locator('#wk-search-input');
  await after.waitFor({ state: 'visible', timeout: 8000 });
  await after.click({ force: true });
  return after;
}

(async () => {
  const server = await serve(wiki);
  const base = 'http://127.0.0.1:' + server.address().port;
  fs.writeFileSync(path.join(SHOT, 'preview-url.txt'), base + '\n');
  console.log('PREVIEW', base);
  const browser = await chromium.launch({ executablePath: chrome, args: ['--no-sandbox', '--disable-dev-shm-usage'] });

  const pages = [
    { name: 'accueil-fr', path: '/fr/', expectMonde: false },
    { name: 'durotar-fr', path: '/fr/zones/durotar/', expectMonde: true, fiche: true },
    { name: 'ency-fr', path: '/fr/encyclopedie/', expectMonde: true },
    { name: 'objet-fr', path: fs.existsSync(path.join(wiki, 'fr/objets/index.html')) ? '/fr/objets/' : '/fr/objets/', expectMonde: false },
    { name: 'pnj-fr', path: fs.existsSync(path.join(wiki, 'fr/creatures/hogger-448/index.html')) ? '/fr/creatures/hogger-448/' : '/fr/creatures/', expectMonde: false },
    { name: 'accueil-en', path: '/en/', expectMonde: false, locale: 'en-US' },
    { name: 'durotar-en', path: '/en/zones/durotar/', expectMonde: true, fiche: true, locale: 'en-US' },
  ];
  const views = [
    { tag: 'pc', w: 1648, h: 928 },
    { tag: 'mobile', w: 390, h: 844 },
    { tag: '4k', w: 3840, h: 2160 },
  ];

  for (const view of views) {
    for (const p of pages) {
      const context = await browser.newContext({ viewport: { width: view.w, height: view.h }, locale: p.locale || 'fr-FR' });
      const page = await context.newPage();
      page.setDefaultTimeout(20000);
      const resp = await page.goto(base + p.path, { waitUntil: 'domcontentloaded' });
      ok(`${p.name}-${view.tag}-http`, resp && resp.ok(), String(resp && resp.status()));
      await waitNav(page);
      const st = await inspect(page);
      ok(`${p.name}-${view.tag}-chrome`, st.v13 && st.catCount === 6 && st.search && st.rail && st.armoryDisabled, JSON.stringify({ cats: st.cats, rail: st.railWidth, armory: st.armoryLabel, overflow: st.overflow }));
      if (p.expectMonde) ok(`${p.name}-${view.tag}-monde-actif`, st.mondeActive, JSON.stringify(st.cats));
      if (view.tag === 'pc') ok(`${p.name}-pc-rail-width`, st.railWidth >= 52 && st.railWidth <= 72, String(st.railWidth));
      if (view.tag === 'mobile') ok(`${p.name}-mobile-no-hscroll`, !st.overflow, 'hscroll');
      if (p.fiche && view.tag !== 'mobile') {
        ok(`${p.name}-${view.tag}-fiche-hero`, st.hero, 'hero');
        ok(`${p.name}-${view.tag}-fiche-lieux-or-card`, st.lieux || st.card, JSON.stringify({ lieux: st.lieux, card: st.card }));
      }
      ok(`${p.name}-${view.tag}-no-outreterre`, !st.outreterre, 'invented Outreterre visible');
      await shot(page, `${p.name}-${view.tag}-${view.w}x${view.h}.png`);
      await context.close();
    }
  }

  // Keyboard + dropdown + rail flyout on Durotar PC
  {
    const context = await browser.newContext({ viewport: { width: 1648, height: 928 }, locale: 'fr-FR' });
    const page = await context.newPage();
    await page.goto(base + '/fr/zones/durotar/', { waitUntil: 'domcontentloaded' });
    await waitNav(page);
    await page.focus('.wk-v13-cats .wk-item[data-wk-cat="monde"] > .wk-top');
    await page.keyboard.press('Enter');
    await page.waitForTimeout(200);
    const open = await page.evaluate(() => document.querySelector('.wk-item[data-wk-cat="monde"] .wk-top')?.getAttribute('aria-expanded') === 'true');
    ok('keyboard-enter-opens-monde', open, '');
    await shot(page, 'durotar-pc-menu-monde-1648x928.png');
    await page.keyboard.press('Escape');
    const closed = await page.evaluate(() => document.querySelector('.wk-item[data-wk-cat="monde"] .wk-top')?.getAttribute('aria-expanded') !== 'true');
    ok('keyboard-escape-closes', closed, '');
    await page.keyboard.press('ArrowRight');
    const focusCat = await page.evaluate(() => document.activeElement?.closest('[data-wk-cat]')?.dataset.wkCat || document.activeElement?.textContent?.trim());
    ok('keyboard-arrow-right', !!focusCat, String(focusCat));
    await page.locator('.wk-v13-rail .wk-v13-rail-btn[data-wk-cat="monde"]').click({ force: true });
    const fly = await page.evaluate(() => {
      const f = document.querySelector('.wk-v13-flyout');
      const text = f?.innerText || '';
      return { hidden: f?.hidden, hasAzeroth: /Azeroth/.test(text), hasKalimdor: /Kalimdor/.test(text), hasEK: /Royaumes de l/.test(text), hasOut: /Outreterre|Outland/.test(text) };
    });
    ok('rail-flyout-monde', fly.hidden === false && fly.hasKalimdor && fly.hasEK && !fly.hasOut, JSON.stringify(fly));
    await shot(page, 'durotar-pc-rail-flyout-monde-1648x928.png');
    await page.locator('.wk-v13-rail-toggle').click({ force: true });
    const full = await page.evaluate(() => document.documentElement.dataset.wkRail);
    ok('rail-toggle-full', full === 'full', full);
    const stored = await page.evaluate(() => localStorage.getItem('wk-rail'));
    ok('rail-pref-stored', stored === 'full', String(stored));
    await shot(page, 'durotar-pc-rail-deplie-1648x928.png');
    await context.close();
  }

  // Search -> Atlas (Gamon), FR
  {
    const context = await browser.newContext({ viewport: { width: 1648, height: 928 }, locale: 'fr-FR' });
    const page = await context.newPage();
    await page.goto(base + '/fr/', { waitUntil: 'domcontentloaded' });
    await waitNav(page);
    const input = await openSearch(page);
    await input.fill('');
    await input.type('Gamon', { delay: 40 });
    await page.waitForTimeout(800);
    await page.locator('.wk-result, .wk-cresults a, .wk-dlist a').first().waitFor({ state: 'visible', timeout: 8000 }).catch(() => null);
    await page.waitForTimeout(800);
    const atlasLink = page.locator('a.wk-result[href*="atlas"], .wk-cresults a[href*="atlas"], .wk-dlist a[href*="atlas"]').first();
    const anyResult = await page.locator('.wk-result, .wk-cresults a').count();
    ok('search-gamon-has-result', anyResult > 0, 'results=' + anyResult);
    await shot(page, 'accueil-pc-recherche-gamon-1648x928.png');
    if (await atlasLink.count()) {
      await Promise.all([
        page.waitForNavigation({ waitUntil: 'domcontentloaded', timeout: 15000 }).catch(() => null),
        atlasLink.click({ force: true }),
      ]);
      await page.waitForTimeout(1200);
      const url = page.url();
      ok('search-gamon-atlas', /atlas/i.test(url), url);
      await shot(page, 'atlas-pc-apres-recherche-gamon-1648x928.png');
    } else {
      ok('search-gamon-atlas', false, 'catalog results present but no atlas href yet');
    }
    await context.close();
  }

  // EN search
  {
    const context = await browser.newContext({ viewport: { width: 1648, height: 928 }, locale: 'en-US' });
    const page = await context.newPage();
    await page.goto(base + '/en/', { waitUntil: 'domcontentloaded' });
    await waitNav(page);
    const armory = await page.textContent('.wk-v13-armory');
    ok('armory-en-label', /Armory \(preparing\)/i.test(armory || ''), armory);
    const cats = await page.$$eval('.wk-v13-cats .wk-top span', els => els.map(e => e.textContent.trim()));
    ok('cats-en', cats.includes('World') && cats.includes('Items') && cats.includes('Tools'), JSON.stringify(cats));
    const input = await openSearch(page);
    await input.type('Hogger', { delay: 40 });
    await page.waitForTimeout(800);
    await shot(page, 'accueil-en-pc-recherche-hogger-1648x928.png');
    await context.close();
  }

  await browser.close();
  server.close();
  console.log('SHOTDIR', SHOT);
  if (fails.length) {
    console.log('FAILURES', fails.length);
    fails.forEach(f => console.log(' -', f));
    process.exitCode = 1;
  } else {
    console.log('ALL_OK');
  }
})().catch((err) => { console.error(err); process.exit(1); });
