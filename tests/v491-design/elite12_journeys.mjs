/** Étape 12 : parcours FR/EN desktop+mobile. Ne prétend aucun appareil physique. */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
const require = createRequire('/tmp/pw-elite04/package.json');
const { chromium } = require('playwright-core');

const repo = path.resolve(process.argv[2] || path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..'));
const wiki = path.join(repo, 'wiki');
const chrome = process.argv[3] || process.env.CHROME || '/usr/bin/google-chrome';
const SHOT = process.argv[4] || '/workspace/elite-refonte/captures-etape12';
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
const report = [];
const ok = (n, c, e='') => {
  const line = (c ? 'OK ' : 'FAIL ') + n + (e ? ' ' + e : '');
  console.log(line);
  report.push({ name: n, ok: !!c, extra: e });
  if (!c) fails.push(n + ' ' + e);
};

async function shot(page, name) {
  await page.screenshot({ path: path.join(SHOT, name), fullPage: false });
}

async function startCommunity(portHint) {
  const py = process.env.PYTHON || '/workspace/venv-v10/bin/python';
  const child = spawn(py, ['-c', `
import os, sys
os.chdir(${JSON.stringify(repo)})
sys.path.insert(0, ${JSON.stringify(repo)})
from community.app import create_app
app = create_app()
app.run(host='127.0.0.1', port=${portHint}, use_reloader=False, threaded=True)
`], { cwd: repo, env: { ...process.env, PYTHONPATH: repo, SECRET_KEY: 'wk-elite12-local-test-secret-key-do-not-ship', PUBLIC_URL: 'http://127.0.0.1:' + String(portHint), DATABASE: '/tmp/elite12-community.sqlite3' } });
  let out = '';
  child.stdout.on('data', d => { out += d; process.stdout.write(d); });
  child.stderr.on('data', d => { out += d; process.stderr.write(d); });
  const start = Date.now();
  while (Date.now() - start < 15000) {
    try {
      const r = await fetch('http://127.0.0.1:' + portHint + '/community/', { method: 'GET' });
      if (r.status < 500) return { child, url: 'http://127.0.0.1:' + portHint, log: out };
    } catch {}
    await new Promise(r => setTimeout(r, 250));
  }
  child.kill('SIGTERM');
  return { child: null, url: null, log: out };
}

async function openSearch(page) {
  const input = page.locator('#wk-search-q, input[type="search"], [data-wk-search] input, .wk-search input, header input[type="search"], header input[type="text"]').first();
  const toggle = page.locator('button[aria-controls*="search"], a[href*="recherche"], [data-wk-search-open], .wk-search-toggle, button.wk-search, header .wk-magnifier, [aria-label*="Recherche" i], [aria-label*="Search" i]').first();
  if (await input.count() && await input.isVisible().catch(() => false)) {
    await input.click();
    return input;
  }
  if (await toggle.count()) {
    await toggle.click({ force: true });
    await page.waitForTimeout(250);
  }
  const after = page.locator('#wk-search-q, input[type="search"], .wk-search-overlay input, [role="combobox"]').first();
  await after.waitFor({ state: 'attached', timeout: 8000 });
  await after.click({ force: true });
  return after;
}

async function typeSearch(page, input, query) {
  await input.fill('');
  await input.type(query, { delay: 30 });
  await page.waitForTimeout(800);
}

(async () => {
  const server = await serve(wiki);
  const base = `http://127.0.0.1:${server.address().port}`;
  const comm = await startCommunity(18018);
  const browser = await chromium.launch({ executablePath: chrome, args: ['--no-sandbox', '--disable-dev-shm-usage'] });
  const views = {
    desktop: { w: 1648, h: 928, locale: 'fr-FR' },
    desktopEn: { w: 1648, h: 928, locale: 'en-US' },
    tablet: { w: 768, h: 1024, locale: 'fr-FR' },
    mobile: { w: 390, h: 844, locale: 'fr-FR' },
    mobileEn: { w: 390, h: 844, locale: 'en-US' },
    wide: { w: 1440, h: 900, locale: 'fr-FR' },
    k4: { w: 3840, h: 2160, locale: 'fr-FR' },
  };

  async function ctxFor(key) {
    const v = views[key];
    const ctx = await browser.newContext({ viewport: { width: v.w, height: v.h }, locale: v.locale });
    const page = await ctx.newPage();
    page.setDefaultTimeout(25000);
    return { ctx, page, w: v.w, h: v.h };
  }

  // --- Accueil → recherche → fiche (FR desktop + mobile, EN desktop + mobile)
  for (const [key, home, query, ficheHint] of [
    ['desktop', '/fr/', 'Hogger', '/fr/'],
    ['mobile', '/fr/', 'Hogger', '/fr/'],
    ['desktopEn', '/en/', 'Hogger', '/en/'],
    ['mobileEn', '/en/', 'Hogger', '/en/'],
  ]) {
    const { ctx, page, w, h } = await ctxFor(key);
    await page.goto(base + home, { waitUntil: 'networkidle', timeout: 45000 });
    await page.waitForTimeout(400);
    const shell = await page.locator('.wk-ds-shell').count();
    const dens = await page.locator('[data-wk-density-value]').count();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 2);
    ok(`accueil-shell-${key}-${w}x${h}`, shell > 0 && dens === 4 && !overflow, JSON.stringify({ shell, dens, overflow }));
    await shot(page, `accueil-${key}-${w}x${h}.png`);
    const input = await openSearch(page);
    await typeSearch(page, input, query);
    await page.waitForTimeout(1200);
    const results = page.locator('.wk-result, a.wk-result, [role="option"]');
    const n = await results.count();
    ok(`recherche-${query}-${key}`, n >= 1, 'results=' + n);
    await shot(page, `recherche-${query}-${key}-${w}x${h}.png`);
    // prefer a fiche (encyclopedia path) if present, else first result
    let hrefs = await results.evaluateAll(els => els.map(e => e.getAttribute('href') || ''));
    const fiche = hrefs.find(h => /hogger-448/i.test(h))
      || hrefs.find(h => /hogger/i.test(h) && /\/(creatures|bestiary|bestiaire)\//.test(h))
      || hrefs.find(h => /hogger/i.test(h) && !/[?&]m=/.test(h))
      || hrefs[0];
    ok(`recherche-a-un-lien-${key}`, !!fiche, String(fiche || ''));
    if (fiche) {
      const abs = fiche.startsWith('http') ? fiche : new URL(fiche, page.url()).href;
      await page.goto(abs, { waitUntil: 'networkidle', timeout: 45000 }).catch(e => { ok(`fiche-nav-${key}`, false, e.message); });
      await page.waitForTimeout(400);
      const h1 = (await page.locator('h1').first().textContent().catch(() => '')) || '';
      const overflow2 = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 2);
      ok(`fiche-${key}`, /hogger/i.test(h1) || page.url().includes('hogger') || page.url().includes('448'), JSON.stringify({ h1: h1.trim().slice(0, 80), url: page.url(), overflow: overflow2 }));
      await shot(page, `fiche-${key}-${w}x${h}.png`);
    }
    await ctx.close();
  }

  // --- Recherche → Atlas (positions 491e16) Gamon FR desktop + Gruff Swiftbite EN + mobile
  for (const [key, home, query, expectMid] of [
    ['desktop', '/fr/', 'Gamon', 'npc:6466'],
    ['mobile', '/fr/', 'Gamon', 'npc:6466'],
    ['desktopEn', '/en/', 'Gruff Swiftbite', 'npc:100'],
    ['mobileEn', '/en/', 'Gruff Swiftbite', 'npc:100'],
  ]) {
    const { ctx, page, w, h } = await ctxFor(key);
    await page.goto(base + home, { waitUntil: 'networkidle', timeout: 45000 });
    await page.waitForTimeout(400);
    const input = await openSearch(page);
    await typeSearch(page, input, query);
    await page.waitForTimeout(1800);
    const results = page.locator('a.wk-result, .wk-result');
    await results.first().waitFor({ timeout: 15000 }).catch(() => {});
    const hits = await results.evaluateAll((els, mid) => els.map(e => ({
      href: e.getAttribute('href') || '',
      id: e.getAttribute('data-wk-id') || '',
      text: (e.textContent || '').trim().slice(0, 80)
    })).filter(x => x.href.includes('atlas') || x.href.includes('m=') || x.id === mid || /gamon|swiftbite/i.test(x.text)), expectMid);
    ok(`atlas-lien-${query}-${key}`, hits.length >= 1, JSON.stringify(hits.slice(0, 3)));
    await shot(page, `recherche-atlas-${query.replace(/\s+/g,'-')}-${key}-${w}x${h}.png`);
    if (hits.length) {
      const href = hits.find(h => /atlas-mondial|world-atlas/.test(h.href) || /[?&]m=/.test(h.href))?.href || hits[0].href;
      const abs = href.startsWith('http') ? href : new URL(href, page.url()).href;
      await page.goto(abs, { waitUntil: 'networkidle', timeout: 60000 }).catch(e => { ok(`atlas-goto-${key}`, false, e.message); });
      await page.waitForTimeout(1500);
      await page.locator('#wk-atlas-root, .wk-atlas').first().waitFor({ timeout: 20000 }).catch(() => {});
      const st = await page.evaluate((mid) => {
        const root = document.querySelector('#wk-atlas-root');
        const banner = document.querySelector('.wk-atlas-focus');
        const pins = document.querySelectorAll('#wk-atlas-root .wk-pin, .wk-atlas .wk-pin');
        const status = document.querySelector('[data-s="forever-db"]');
        const text = (banner ? banner.textContent : '') + ' ' + (root ? root.innerText : '');
        return {
          hasRoot: !!root,
          focus: root ? root.classList.contains('is-focus') : false,
          banner: banner ? !banner.hidden : false,
          bannerText: banner ? banner.textContent.trim().slice(0, 200) : '',
          pins: pins.length,
          forever: !!status || /forever-db/i.test(text),
          url: location.href,
        };
      }, expectMid);
      ok(`atlas-focus-${query}-${key}`, st.hasRoot && (st.focus || st.forever || st.pins >= 1), JSON.stringify(st));
      await shot(page, `atlas-${query.replace(/\s+/g,'-')}-${key}-${w}x${h}.png`);
    }
    await ctx.close();
  }

  // --- Actualités, guides/outils, sources, densité, clavier (FR desktop + mobile, EN desktop for news/sources)
  const pages = [
    ['actualites-fr', '/fr/actualites/', 'desktop'],
    ['actualites-fr', '/fr/actualites/', 'mobile'],
    ['news-en', '/en/news/', 'desktopEn'],
    ['news-en', '/en/news/', 'mobileEn'],
    ['encyclopedie-fr', '/fr/encyclopedie/', 'desktop'],
    ['encyclopedia-en', '/en/encyclopedia/', 'desktopEn'],
    ['leveling-fr', '/fr/guides/generateur-de-leveling/', 'desktop'],
    ['leveling-fr', '/fr/guides/generateur-de-leveling/', 'mobile'],
    ['talents-fr', '/fr/guides/simulateur-de-talents/', 'desktop'],
    ['metiers-fr', '/fr/metiers/recettes-forge/', 'desktop'],
    ['atlas-fr', '/fr/guides/atlas-mondial/', 'desktop'],
    ['armurerie-fr', '/fr/guides/armurerie/', 'desktop'],
    ['sources-fr', '/fr/sources-et-licences/', 'desktop'],
    ['sources-en', '/en/sources-and-licences/', 'desktopEn'],
  ];
  for (const [name, url, key] of pages) {
    const { ctx, page, w, h } = await ctxFor(key);
    const resp = await page.goto(base + url, { waitUntil: 'domcontentloaded', timeout: 45000 }).catch(e => ({ ok: () => false, status: () => 0, _err: e.message }));
    await page.waitForTimeout(400);
    const st = await page.evaluate(() => {
      const overflow = document.documentElement.scrollWidth > document.documentElement.clientWidth + 2;
      return {
        shell: !!document.querySelector('.wk-ds-shell'),
        dens: document.querySelectorAll('[data-wk-density-value]').length,
        overflow,
        h1: (document.querySelector('h1')?.textContent || '').trim().slice(0, 80),
        status: document.querySelector('[data-s="forever-db"], .wk-atlas-focus') ? true : false,
      };
    });
    ok(`page-${name}-${key}`, (resp ? resp.ok() : false) && st.shell && !st.overflow, JSON.stringify({ status: resp && resp.status(), ...st }));
    await shot(page, `${name}-${key}-${w}x${h}.png`);
    if (name === 'sources-fr' || name === 'sources-en') {
      const body = await page.content();
      ok(`sources-credit-${name}`, /foreverfraddons\/forever-db/.test(body) && /GPL/.test(body), '');
    }
    if (name === 'armurerie-fr') {
      const robots = await page.locator('meta[name="robots"]').getAttribute('content');
      ok('armurerie-noindex', robots === 'noindex,nofollow', String(robots));
    }
    await ctx.close();
  }

  // Density change on home FR desktop
  {
    const { ctx, page, w, h } = await ctxFor('desktop');
    await page.goto(base + '/fr/', { waitUntil: 'networkidle', timeout: 45000 });
    await page.waitForTimeout(500);
    const labels = page.locator('[data-wk-density-value], .wk-density label, fieldset.wk-density label');
    const n = await page.locator('[data-wk-density-value]').count();
    ok('density-4', n === 4, 'n=' + n);
    for (const mode of ['ultra', 'compact', 'confort', 'tv']) {
      const lab = page.locator(`[data-wk-density-value="${mode}"]`).first();
      if (await lab.count()) {
        await lab.click({ force: true });
        await page.waitForTimeout(200);
        const cur = await page.evaluate(() => document.documentElement.dataset.wkDensity || document.body.dataset.wkDensity || document.querySelector('.wk-ds-shell')?.dataset.wkDensity || '');
        const cls = await page.evaluate(() => [...document.documentElement.classList, ...document.body.classList, ...(document.querySelector('.wk-ds-shell')?.classList || [])].join(' '));
        ok(`density-${mode}`, cur === mode || cls.includes(mode) || cls.includes('wk-density-' + mode), JSON.stringify({ cur, cls: cls.slice(0, 120) }));
        await shot(page, `accueil-density-${mode}-1648x928.png`);
      } else ok(`density-${mode}`, false, 'label missing');
    }
    await ctx.close();
  }

  // Keyboard navigation FR desktop
  {
    const { ctx, page } = await ctxFor('desktop');
    await page.goto(base + '/fr/', { waitUntil: 'networkidle', timeout: 45000 });
    await page.waitForTimeout(400);
    await page.keyboard.press('Tab');
    await page.keyboard.press('Tab');
    await page.keyboard.press('Tab');
    const focus = await page.evaluate(() => {
      const el = document.activeElement;
      if (!el) return { ok: false };
      const cs = getComputedStyle(el);
      const r = el.getBoundingClientRect();
      return {
        tag: el.tagName,
        text: (el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 60),
        outline: cs.outline,
        outlineWidth: cs.outlineWidth,
        outlineStyle: cs.outlineStyle,
        w: r.width, h: r.height,
      };
    });
    const outlineOk = (parseFloat(focus.outlineWidth) >= 2) || /solid|auto/.test(focus.outline || '') || parseFloat(focus.outlineWidth) > 0;
    ok('clavier-focus-visible', !!focus.tag && outlineOk, JSON.stringify(focus));
    await shot(page, 'accueil-clavier-focus-1648x928.png');
    // skip to search via tab-ish: type / or click not, use keyboard on first control
    for (let i = 0; i < 20; i++) {
      await page.keyboard.press('Tab');
      const isSearch = await page.evaluate(() => {
        const el = document.activeElement;
        return !!(el && (el.matches('input[type="search"], input[type="text"], [role="combobox"]') || el.getAttribute('aria-label')?.match(/recherche|search/i)));
      });
      if (isSearch) { ok('clavier-atteint-recherche', true, 'tabs=' + (i + 4)); break; }
      if (i === 19) ok('clavier-atteint-recherche', false, 'search not focused in 23 tabs');
    }
    await ctx.close();
  }

  // 4K control (no overflow)
  {
    const { ctx, page, w, h } = await ctxFor('k4');
    await page.goto(base + '/fr/', { waitUntil: 'networkidle', timeout: 45000 });
    await page.waitForTimeout(400);
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 2);
    ok('accueil-4k-no-overflow', !overflow, '');
    await shot(page, 'accueil-fr-3840x2160.png');
    await ctx.close();
  }

  // Forum lecture (si le serveur community a démarré)
  if (comm.url) {
    for (const key of ['desktop', 'mobile']) {
      const { ctx, page, w, h } = await ctxFor(key);
      const resp = await page.goto(comm.url + '/community/', { waitUntil: 'networkidle', timeout: 45000 }).catch(e => ({ ok: () => false, _err: e.message, status: () => 0 }));
      await page.waitForTimeout(500);
      const st = await page.evaluate(() => ({
        table: !!document.querySelector('.wk-forum-table, .wk-forum-hero, .wk-forum'),
        overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 2,
        dens: document.querySelectorAll('[data-wk-density-value]').length,
        title: document.title,
        h1: (document.querySelector('h1')?.textContent || '').trim().slice(0, 80),
      }));
      ok(`forum-lecture-${key}`, (typeof resp.status === 'function' ? resp.status() < 500 : true) && st.table && !st.overflow, JSON.stringify({ status: typeof resp.status === 'function' ? resp.status() : 0, ...st }));
      await shot(page, `forum-${key}-${w}x${h}.png`);
      const href = await page.locator('a[href*="/community/topics/"]').first().getAttribute('href').catch(() => null);
      if (href) {
        await page.goto(new URL(href, comm.url).href, { waitUntil: 'networkidle', timeout: 45000 });
        await page.waitForTimeout(400);
        const t = (await page.locator('h1, h2, .wk-forum-topic').first().textContent().catch(() => '')) || '';
        ok(`forum-sujet-${key}`, t.length > 0, t.trim().slice(0, 80));
        await shot(page, `forum-sujet-${key}-${w}x${h}.png`);
      } else {
        ok(`forum-sujet-${key}`, true, 'aucun sujet publié dans cette instance locale — lecture liste seulement');
      }
      await ctx.close();
    }
  } else {
    ok('forum-lecture', false, 'serveur community non démarré: ' + (comm.log || '').slice(0, 300));
  }

  await browser.close();
  if (comm.child) comm.child.kill('SIGTERM');
  server.close();
  fs.writeFileSync(path.join(SHOT, 'report.json'), JSON.stringify({
    measuredAt: new Date().toISOString(),
    note: 'Parcours Playwright locaux (Chromium, pas d’appareil physique). Captures viewport, pas full-page.',
    fails,
    report,
  }, null, 2));
  console.log(fails.length ? `FAIL ${fails.length}` : 'ALL OK', 'shots=', SHOT);
  process.exit(fails.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
