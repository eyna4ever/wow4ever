/** Étape 13f : tableaux, fil d’Ariane, lieux à 1024, gabarits sans débordement de page. */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire('/tmp/pw-elite04/package.json');
const { chromium } = require('playwright-core');

const repo = path.resolve(process.argv[2] || path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..'));
const wiki = path.join(repo, 'wiki');
const chrome = process.argv[3] || process.env.CHROME || '/usr/bin/google-chrome';
const SHOT = process.argv[4] || '/workspace/elite-refonte/captures-etape13f';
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
function measures() {
  const sw = document.documentElement.scrollWidth;
  const cw = document.documentElement.clientWidth;
  const cards = !!document.querySelector('.wk-v13-is-cards');
  const firstCard = document.querySelector('.wk-v13-is-cards tbody tr');
  const cardText = (firstCard?.innerText || '').replace(/\s+/g, ' ').trim();
  const ths = [...document.querySelectorAll('main thead th, .wk-table-wrap thead th')].map((th) => {
    const r = th.getBoundingClientRect();
    return { t: th.innerText.replace(/\s+/g, ' ').trim(), w: Math.round(r.width), h: Math.round(r.height) };
  });
  const typeSplit = ths.some((th) => /^(TY|PE|DAT|E)$/i.test(th.t) || (th.t === 'TYPE' && th.h > 36 && th.w < 36));
  const tabs = document.querySelector('.v39-tabs');
  const tabCut = !!(tabs && [...tabs.querySelectorAll('a, [aria-current]')].some((a) => a.scrollWidth > a.clientWidth + 1));
  const lieux = document.querySelector('.wk-v13-lieux');
  const lr = lieux?.getBoundingClientRect();
  const crumbs = document.querySelector('.v2-crumbs');
  return {
    overflow: sw > cw + 1,
    scrollWidth: sw,
    clientWidth: cw,
    cards,
    cardText: cardText.slice(0, 280),
    hasDateInCard: /Date|novembre|November|2026/i.test(cardText),
    hasTypeInCard: /\bType\b|\bObjet\b|\bItem\b/i.test(cardText),
    typeSplit,
    ths,
    tabCut,
    tabScroll: !!(tabs && tabs.scrollWidth > tabs.clientWidth + 2),
    lieuxInView: !!(lr && lr.top < window.innerHeight - 8 && lr.height > 8),
    lieuxTop: lr ? Math.round(lr.top) : null,
    crumbsText: (crumbs?.innerText || '').replace(/\s+/g, ' ').trim(),
    crumbsH: crumbs ? Math.round(crumbs.getBoundingClientRect().height) : 0,
    outreterre: /Outreterre|\bOutland\b/i.test(document.body.innerText),
  };
}

const TEMPLATES = [
  ['objet-liste-fr', '/fr/objets/', true],
  ['objet-liste-en', '/en/items/', true],
  ['objet-liste-montures-fr', '/fr/objets/montures/', true],
  ['objet-fiche-fr', '/fr/objets/talisman-de-fleau-des-worgens/', false],
  ['pnj-liste-fr', '/fr/creatures/', true],
  ['pnj-fiche-fr', '/fr/creatures/hogger-448/', false],
  ['quetes-fr', '/fr/quetes/', true],
  ['ency-fr', '/fr/encyclopedie/', false],
  ['ency-en', '/en/encyclopedia/', false],
  ['guides-fr', '/fr/guides/', true],
  ['metiers-fr', '/fr/metiers/', true],
  ['talents-fr', '/fr/guides/simulateur-de-talents/', false],
  ['atlas-fr', '/fr/guides/atlas-mondial/', false],
  ['zone-fr', '/fr/zones/durotar/', false],
  ['zone-en', '/en/zones/durotar/', false],
];

const WIDTHS = [
  [360, 800, true],
  [390, 844, true],
  [430, 800, true],
  [768, 1024, true],
  [1024, 768, false],
  [1648, 928, false],
  [3840, 2160, false],
];

(async () => {
  const server = await serve(wiki);
  const base = 'http://127.0.0.1:' + server.address().port;
  fs.writeFileSync(path.join(SHOT, 'preview-url.txt'), base + '\n');
  console.log('PREVIEW', base);
  const browser = await chromium.launch({ executablePath: chrome, args: ['--no-sandbox', '--disable-dev-shm-usage'] });

  // Featured shots first
  {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, locale: 'fr-FR', isMobile: true, hasTouch: true });
    const page = await ctx.newPage();
    await page.goto(base + '/fr/objets/', { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => document.documentElement.classList.contains('wk-v13') && document.querySelector('.wk-v13-table-wrap, .wk-table-wrap, .wk-v13-is-cards'), { timeout: 12000 });
    const tbl = page.locator('main table').first();
    if (await tbl.count()) await tbl.scrollIntoViewIfNeeded();
    await page.waitForTimeout(250);
    const st = await page.evaluate(measures);
    ok('objet-liste-390-no-hscroll', !st.overflow && st.scrollWidth === 390, JSON.stringify({ sw: st.scrollWidth, cw: st.clientWidth }));
    ok('objet-liste-390-cards', st.cards && st.hasDateInCard && st.hasTypeInCard, st.cardText);
    ok('objet-liste-390-headers', !st.typeSplit, JSON.stringify(st.ths));
    ok('objet-liste-390-no-outreterre', !st.outreterre, '');
    await shot(page, 'apres-objet-liste-fr-mobile-390x844.png');
    await ctx.close();
  }
  {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, locale: 'fr-FR', isMobile: true, hasTouch: true });
    const page = await ctx.newPage();
    await page.goto(base + '/fr/objets/montures/', { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => document.documentElement.classList.contains('wk-v13'), { timeout: 12000 });
    const tbl = page.locator('main table').first();
    if (await tbl.count()) await tbl.scrollIntoViewIfNeeded();
    await page.waitForTimeout(200);
    const st = await page.evaluate(measures);
    ok('montures-390-no-hscroll', !st.overflow && st.scrollWidth === 390, JSON.stringify({ sw: st.scrollWidth }));
    ok('montures-390-tabs-intact', !st.tabCut, '');
    await shot(page, 'apres-objet-liste-montures-fr-mobile-390x844.png');
    await ctx.close();
  }
  {
    const ctx = await browser.newContext({ viewport: { width: 1024, height: 768 }, locale: 'fr-FR' });
    const page = await ctx.newPage();
    await page.goto(base + '/fr/zones/durotar/', { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => document.querySelector('.wk-v13-lieux') && document.documentElement.classList.contains('wk-v13'), { timeout: 12000 });
    await page.waitForTimeout(400);
    const st = await page.evaluate(measures);
    ok('durotar-1024-no-hscroll', !st.overflow, JSON.stringify({ sw: st.scrollWidth, cw: st.clientWidth }));
    ok('durotar-1024-lieux-visible', st.lieuxInView, 'top=' + st.lieuxTop);
    ok('durotar-1024-crumbs', /Accueil.*Durotar/i.test(st.crumbsText), st.crumbsText);
    await shot(page, 'apres-durotar-fr-1024x768.png');
    await ctx.close();
  }
  {
    const ctx = await browser.newContext({ viewport: { width: 360, height: 800 }, locale: 'fr-FR', isMobile: true, hasTouch: true });
    const page = await ctx.newPage();
    await page.goto(base + '/fr/zones/durotar/', { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => document.documentElement.classList.contains('wk-v13'), { timeout: 12000 });
    await page.waitForTimeout(200);
    const st = await page.evaluate(measures);
    ok('durotar-360-no-hscroll', !st.overflow && st.scrollWidth === 360, JSON.stringify({ sw: st.scrollWidth }));
    ok('durotar-360-crumbs', /Accueil/.test(st.crumbsText) && /Durotar/.test(st.crumbsText), st.crumbsText + ' h=' + st.crumbsH);
    await shot(page, 'apres-durotar-fr-360.png');
    await ctx.close();
  }

  // Grid of templates × widths (subset per width to stay thorough but finite)
  const byWidth = {
    360: ['objet-liste-fr', 'pnj-liste-fr', 'quetes-fr', 'ency-fr', 'zone-fr', 'guides-fr'],
    390: TEMPLATES.map((t) => t[0]),
    430: ['objet-liste-fr', 'objet-liste-en', 'pnj-fiche-fr', 'metiers-fr', 'talents-fr', 'zone-fr'],
    768: ['objet-liste-fr', 'montures-fr', 'pnj-liste-fr', 'quetes-fr', 'ency-fr', 'zone-fr', 'guides-fr', 'talents-fr'],
    1024: ['objet-liste-fr', 'objet-liste-montures-fr', 'pnj-fiche-fr', 'quetes-fr', 'ency-fr', 'zone-fr', 'metiers-fr', 'atlas-fr'],
    1648: TEMPLATES.map((t) => t[0]),
    3840: ['objet-liste-fr', 'pnj-fiche-fr', 'ency-fr', 'zone-fr', 'guides-fr', 'atlas-fr'],
  };
  // typo fix: 768 list used montures-fr alias
  byWidth[768] = byWidth[768].map((n) => n === 'montures-fr' ? 'objet-liste-montures-fr' : n);

  const lookup = Object.fromEntries(TEMPLATES.map((t) => [t[0], t]));
  for (const [w, h, mobile] of WIDTHS) {
    const names = byWidth[w] || [];
    for (const name of names) {
      const tpl = lookup[name];
      if (!tpl) { ok(name + '-' + w + '-known', false, 'missing template'); continue; }
      const [, url, hasTable] = tpl;
      const ctx = await browser.newContext({ viewport: { width: w, height: h }, locale: url.startsWith('/en/') ? 'en-US' : 'fr-FR', isMobile: mobile, hasTouch: mobile });
      const page = await ctx.newPage();
      const resp = await page.goto(base + url, { waitUntil: 'domcontentloaded', timeout: 20000 }).catch((e) => e);
      const status = resp && resp.status ? resp.status() : 0;
      ok(name + '-' + w + '-http', status && status < 400, String(status));
      await page.waitForFunction(() => document.documentElement.classList.contains('wk-v13'), { timeout: 10000 }).catch(() => null);
      if (hasTable) {
        const tbl = page.locator('main table').first();
        if (await tbl.count()) await tbl.scrollIntoViewIfNeeded().catch(() => null);
      }
      await page.waitForTimeout(180);
      const st = await page.evaluate(measures);
      const widthOk = mobile && w <= 430 ? (!st.overflow && st.scrollWidth === w) : !st.overflow;
      ok(name + '-' + w + '-no-page-hscroll', widthOk, JSON.stringify({ sw: st.scrollWidth, cw: st.clientWidth, overflow: st.overflow }));
      if (name.startsWith('objet-liste') && w <= 430 && hasTable) {
        ok(name + '-' + w + '-readable', st.cards || !st.typeSplit, JSON.stringify({ cards: st.cards, typeSplit: st.typeSplit, card: st.cardText }));
      }
      if (name.startsWith('zone') && w === 1024) {
        ok(name + '-' + w + '-lieux', st.lieuxInView, 'top=' + st.lieuxTop);
      }
      ok(name + '-' + w + '-no-outreterre', !st.outreterre, '');
      if ((name === 'objet-liste-fr' && [360, 430, 768, 1648, 3840].includes(w)) ||
          (name === 'ency-fr' && [390, 1648].includes(w)) ||
          (name === 'pnj-fiche-fr' && [390, 1648].includes(w)) ||
          (name === 'talents-fr' && [390, 768].includes(w)) ||
          (name === 'atlas-fr' && [390, 1648].includes(w)) ||
          (name === 'zone-fr' && [768, 1648, 3840].includes(w))) {
        await shot(page, `apres-${name}-${w}.png`);
      }
      await ctx.close();
    }
  }

  await browser.close();
  server.close();
  console.log('SHOTDIR', SHOT);
  if (fails.length) {
    console.log('FAILURES', fails.length);
    fails.forEach((f) => console.log(' -', f));
    process.exitCode = 1;
  } else console.log('ALL_OK');
})().catch((err) => { console.error(err); process.exit(1); });
