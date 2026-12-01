/** Étape 14 : sommaire maquette, bandeau/rail, fiches harmonisées, pas de débordement. */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire('/tmp/pw-elite04/package.json');
const { chromium } = require('playwright-core');

const repo = path.resolve(process.argv[2] || path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..'));
const wiki = path.join(repo, 'wiki');
const chrome = process.argv[3] || process.env.CHROME || '/usr/bin/google-chrome';
const SHOT = process.argv[4] || '/workspace/elite-refonte/captures-etape14';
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
  if (!c) fails.push(n + ' ' + e);
};
async function shot(page, name) {
  await page.screenshot({ path: path.join(SHOT, name), fullPage: false });
}

function measures() {
  const sw = document.documentElement.scrollWidth;
  const cw = document.documentElement.clientWidth;
  const hero = document.querySelector('.wk-v13-fiche-hero');
  const panoAside = document.querySelector('.wk-v13-aside-pano');
  const card = document.querySelector('.wk-v13-card');
  const lieux = document.querySelector('.wk-v13-lieux');
  const lr = lieux?.getBoundingClientRect();
  const crumbs = document.querySelector('.v2-crumbs');
  const forum = document.querySelector('.wk-v13-rail-foot a[href="/community/"], .wk-v13-rail-foot a[href$="/community/"]');
  const cats = document.querySelector('.wk-v13-cats, #wk-nav > .wk-menu');
  const rail = document.querySelector('.wk-v13-rail');
  const map = document.querySelector('#carte-interactive, .wk-map-frame, .wk-panel-map');
  const sheet = document.querySelector('.wk-v13-sheet');
  const footer = document.body.innerText;
  return {
    overflow: sw > cw + 1,
    scrollWidth: sw,
    clientWidth: cw,
    copyOnly: !!hero?.classList.contains('is-copy-only'),
    split: document.body.classList.contains('wk-v13-sommaire-split'),
    panoInAside: !!(panoAside && panoAside.querySelector('img')),
    panoVisible: !!(panoAside && (() => { const r = panoAside.getBoundingClientRect(); return r.height > 80 && r.top < 520 && r.width > 80; })()),
    panoTop: panoAside ? Math.round(panoAside.getBoundingClientRect().top) : null,
    panoInHero: !!(hero && hero.querySelector('img, .wk-pilot-pano')),
    cardTitle: (card?.querySelector('h2')?.innerText || '').trim(),
    cardIcons: card ? card.querySelectorAll('.wk-key-icon').length : 0,
    cardText: (card?.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 400),
    typeExterieure: /Zone extérieure/i.test(card?.innerText || ''),
    level115: /1\s*[–-]\s*15/.test(card?.innerText || ''),
    lieuxInView: !!(lr && lr.top < window.innerHeight - 8 && lr.height > 8),
    lieuxTop: lr ? Math.round(lr.top) : null,
    crumbsText: (crumbs?.innerText || '').replace(/\s+/g, ' ').trim(),
    forumHref: forum?.getAttribute('href') || '',
    catsCount: cats ? cats.querySelectorAll('.wk-item, [data-wk-cat]').length : 0,
    railPresent: !!rail,
    mapPresent: !!map,
    sheetPresent: !!sheet,
    outreterre: /Outreterre|\bOutland\b/i.test(document.body.innerText),
    gamepad: /gamepad|télécommande|telecommande/i.test(document.body.innerText),
    footerOk: /Site indépendant et non officiel de Blizzard Entertainment/.test(footer),
  };
}

const TEMPLATES = [
  ['objet-liste-fr', '/fr/objets/'],
  ['objet-liste-en', '/en/items/'],
  ['objet-fiche-fr', '/fr/objets/talisman-de-fleau-des-worgens/'],
  ['montures-fr', '/fr/objets/montures/'],
  ['pnj-liste-fr', '/fr/creatures/'],
  ['pnj-fiche-fr', '/fr/creatures/hogger-448/'],
  ['quetes-fr', '/fr/quetes/'],
  ['ency-fr', '/fr/encyclopedie/'],
  ['ency-en', '/en/encyclopedia/'],
  ['guides-fr', '/fr/guides/'],
  ['metiers-fr', '/fr/metiers/'],
  ['talents-fr', '/fr/guides/simulateur-de-talents/'],
  ['atlas-fr', '/fr/guides/atlas-mondial/'],
  ['zone-fr', '/fr/zones/durotar/'],
  ['zone-en', '/en/zones/durotar/'],
];

const WIDTHS = [
  [360, 800, true],
  [390, 844, true],
  [768, 1024, false],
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

  // P1 focus: Durotar PC sommaire vs maquette
  {
    const ctx = await browser.newContext({ viewport: { width: 1648, height: 928 }, locale: 'fr-FR' });
    const page = await ctx.newPage();
    await page.goto(base + '/fr/zones/durotar/', { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => document.querySelector('.wk-v13-card') && document.documentElement.classList.contains('wk-v13'), { timeout: 15000 });
    await page.waitForTimeout(450);
    const st = await page.evaluate(measures);
    ok('durotar-1648-no-hscroll', !st.overflow, JSON.stringify({ sw: st.scrollWidth, cw: st.clientWidth }));
    ok('durotar-1648-sommaire-split', st.copyOnly && st.split && st.panoInAside && st.panoVisible && !st.panoInHero, JSON.stringify({ copyOnly: st.copyOnly, split: st.split, panoAside: st.panoInAside, panoVisible: st.panoVisible, panoTop: st.panoTop, panoHero: st.panoInHero }));
    ok('durotar-1648-card', /Durotar/i.test(st.cardTitle) && st.cardIcons >= 4 && /Kalimdor/.test(st.cardText) && /Horde/.test(st.cardText), st.cardTitle + ' | ' + st.cardText);
    ok('durotar-1648-no-invented-type-level', !st.typeExterieure && !st.level115, st.cardText);
    ok('durotar-1648-map', st.mapPresent, '');
    ok('durotar-1648-cats', st.catsCount >= 6, String(st.catsCount));
    ok('durotar-1648-rail', st.railPresent, '');
    ok('durotar-1648-forum-community', st.forumHref === '/community/' || st.forumHref.endsWith('/community/'), st.forumHref);
    ok('durotar-1648-footer', st.footerOk, '');
    ok('durotar-1648-no-outreterre', !st.outreterre, '');
    ok('durotar-1648-no-gamepad', !st.gamepad, '');
    await shot(page, 'apres-durotar-fr-pc-1648.png');
    // rail flyout
    const btn = page.locator('.wk-v13-rail-btn[data-wk-cat="monde"]');
    if (await btn.count()) {
      await btn.click();
      await page.waitForTimeout(200);
      const open = await page.evaluate(() => {
        const f = document.getElementById('wk-v13-flyout');
        return !!(f && !f.hidden && /Kalimdor/i.test(f.innerText) && !/Outreterre|Outland/i.test(f.innerText));
      });
      ok('durotar-1648-rail-flyout-monde', open, '');
      await shot(page, 'apres-durotar-fr-pc-rail-flyout-1648.png');
      await page.keyboard.press('Escape').catch(() => null);
    }
    await ctx.close();
  }

  // 1024: pas de split (lieux au-dessus du pli, hero compact)
  {
    const ctx = await browser.newContext({ viewport: { width: 1024, height: 768 }, locale: 'fr-FR' });
    const page = await ctx.newPage();
    await page.goto(base + '/fr/zones/durotar/', { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => document.querySelector('.wk-v13-lieux') && document.documentElement.classList.contains('wk-v13'), { timeout: 15000 });
    await page.waitForTimeout(400);
    const st = await page.evaluate(measures);
    ok('durotar-1024-no-hscroll', !st.overflow, JSON.stringify({ sw: st.scrollWidth }));
    ok('durotar-1024-no-split', !st.split && !st.copyOnly, JSON.stringify({ split: st.split, copyOnly: st.copyOnly }));
    ok('durotar-1024-lieux-visible', st.lieuxInView, 'top=' + st.lieuxTop);
    ok('durotar-1024-crumbs', /Accueil/.test(st.crumbsText) && /Durotar/.test(st.crumbsText), st.crumbsText);
    await shot(page, 'apres-durotar-fr-1024x768.png');
    await ctx.close();
  }

  // Mobile 360 / 390
  {
    const ctx = await browser.newContext({ viewport: { width: 360, height: 800 }, locale: 'fr-FR', isMobile: true, hasTouch: true });
    const page = await ctx.newPage();
    await page.goto(base + '/fr/zones/durotar/', { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => document.documentElement.classList.contains('wk-v13'), { timeout: 15000 });
    await page.waitForTimeout(250);
    const st = await page.evaluate(measures);
    ok('durotar-360-no-hscroll', !st.overflow && st.scrollWidth === 360, JSON.stringify({ sw: st.scrollWidth }));
    ok('durotar-360-no-split', !st.split, '');
    ok('durotar-360-crumbs', /Accueil/.test(st.crumbsText) && /Durotar/.test(st.crumbsText), st.crumbsText);
    await shot(page, 'apres-durotar-fr-mobile-360.png');
    await ctx.close();
  }
  {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, locale: 'fr-FR', isMobile: true, hasTouch: true });
    const page = await ctx.newPage();
    await page.goto(base + '/fr/zones/durotar/', { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => document.documentElement.classList.contains('wk-v13'), { timeout: 15000 });
    await page.waitForTimeout(250);
    const st = await page.evaluate(measures);
    ok('durotar-390-no-hscroll', !st.overflow && st.scrollWidth === 390, JSON.stringify({ sw: st.scrollWidth }));
    await shot(page, 'apres-durotar-fr-mobile-390.png');
    await ctx.close();
  }

  // EN Durotar PC
  {
    const ctx = await browser.newContext({ viewport: { width: 1648, height: 928 }, locale: 'en-US' });
    const page = await ctx.newPage();
    await page.goto(base + '/en/zones/durotar/', { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => document.querySelector('.wk-v13-card') && document.documentElement.classList.contains('wk-v13'), { timeout: 15000 });
    await page.waitForTimeout(400);
    const st = await page.evaluate(measures);
    ok('durotar-en-1648-no-hscroll', !st.overflow, JSON.stringify({ sw: st.scrollWidth }));
    ok('durotar-en-1648-split', st.copyOnly && st.panoInAside, '');
    ok('durotar-en-1648-no-outreterre', !st.outreterre, '');
    await shot(page, 'apres-durotar-en-pc-1648.png');
    await ctx.close();
  }

  // Hogger / objet : encarts harmonisés, pas de débordement
  {
    const ctx = await browser.newContext({ viewport: { width: 1648, height: 928 }, locale: 'fr-FR' });
    const page = await ctx.newPage();
    await page.goto(base + '/fr/creatures/hogger-448/', { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => document.documentElement.classList.contains('wk-v13'), { timeout: 15000 });
    await page.waitForTimeout(250);
    const st = await page.evaluate(measures);
    ok('hogger-1648-no-hscroll', !st.overflow, JSON.stringify({ sw: st.scrollWidth }));
    ok('hogger-1648-sheet', st.sheetPresent, '');
    ok('hogger-1648-footer', st.footerOk, '');
    await shot(page, 'apres-pnj-fiche-fr-pc-1648.png');
    await ctx.close();
  }
  {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, locale: 'fr-FR', isMobile: true, hasTouch: true });
    const page = await ctx.newPage();
    await page.goto(base + '/fr/creatures/hogger-448/', { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => document.documentElement.classList.contains('wk-v13'), { timeout: 15000 });
    await page.waitForTimeout(200);
    const st = await page.evaluate(measures);
    ok('hogger-390-no-hscroll', !st.overflow && st.scrollWidth === 390, JSON.stringify({ sw: st.scrollWidth }));
    await shot(page, 'apres-pnj-fiche-fr-mobile-390.png');
    await ctx.close();
  }

  // 4K Durotar
  {
    const ctx = await browser.newContext({ viewport: { width: 3840, height: 2160 }, locale: 'fr-FR' });
    const page = await ctx.newPage();
    await page.goto(base + '/fr/zones/durotar/', { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => document.querySelector('.wk-v13-card') && document.documentElement.classList.contains('wk-v13'), { timeout: 15000 });
    await page.waitForTimeout(400);
    const st = await page.evaluate(measures);
    ok('durotar-4k-no-hscroll', !st.overflow, JSON.stringify({ sw: st.scrollWidth, cw: st.clientWidth }));
    ok('durotar-4k-split', st.copyOnly && st.panoInAside, '');
    ok('durotar-4k-no-gamepad', !st.gamepad, '');
    await shot(page, 'apres-durotar-fr-4k-3840.png');
    await ctx.close();
  }

  // Sample grid: overflow FR/EN
  const byWidth = {
    360: ['objet-liste-fr', 'pnj-fiche-fr', 'quetes-fr', 'ency-fr', 'zone-fr', 'guides-fr'],
    390: ['objet-liste-fr', 'objet-liste-en', 'objet-fiche-fr', 'montures-fr', 'pnj-fiche-fr', 'quetes-fr', 'ency-fr', 'ency-en', 'guides-fr', 'metiers-fr', 'talents-fr', 'zone-fr', 'zone-en'],
    768: ['objet-liste-fr', 'montures-fr', 'pnj-fiche-fr', 'quetes-fr', 'ency-fr', 'zone-fr', 'guides-fr', 'talents-fr'],
    1024: ['objet-liste-fr', 'pnj-fiche-fr', 'quetes-fr', 'ency-fr', 'zone-fr', 'metiers-fr', 'atlas-fr'],
    1648: ['objet-liste-fr', 'objet-liste-en', 'objet-fiche-fr', 'pnj-fiche-fr', 'quetes-fr', 'ency-fr', 'guides-fr', 'metiers-fr', 'atlas-fr', 'zone-fr', 'zone-en', 'talents-fr'],
    3840: ['objet-liste-fr', 'pnj-fiche-fr', 'ency-fr', 'zone-fr', 'guides-fr', 'atlas-fr'],
  };
  const lookup = Object.fromEntries(TEMPLATES.map((t) => [t[0], t]));
  for (const [w, h, mobile] of WIDTHS) {
    for (const name of (byWidth[w] || [])) {
      const tpl = lookup[name];
      if (!tpl) { ok(name + '-' + w + '-known', false, 'missing'); continue; }
      const url = tpl[1];
      const ctx = await browser.newContext({ viewport: { width: w, height: h }, locale: url.startsWith('/en/') ? 'en-US' : 'fr-FR', isMobile: mobile, hasTouch: mobile });
      const page = await ctx.newPage();
      const resp = await page.goto(base + url, { waitUntil: 'domcontentloaded', timeout: 20000 }).catch((e) => e);
      const status = resp && resp.status ? resp.status() : 0;
      ok(name + '-' + w + '-http', status && status < 400, String(status));
      await page.waitForFunction(() => document.documentElement.classList.contains('wk-v13'), { timeout: 10000 }).catch(() => null);
      await page.waitForTimeout(160);
      const st = await page.evaluate(measures);
      const widthOk = mobile && w <= 430 ? (!st.overflow && st.scrollWidth === w) : !st.overflow;
      ok(name + '-' + w + '-no-page-hscroll', widthOk, JSON.stringify({ sw: st.scrollWidth, cw: st.clientWidth }));
      ok(name + '-' + w + '-no-outreterre', !st.outreterre, '');
      if ((name === 'objet-liste-fr' && [390, 1648].includes(w)) ||
          (name === 'ency-fr' && [390, 1648].includes(w)) ||
          (name === 'metiers-fr' && [1648].includes(w)) ||
          (name === 'guides-fr' && [390].includes(w))) {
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
