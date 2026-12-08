/**
 * elite-06: FR Atlas / FR zone maps show French filter labels and official FR names;
 * EN pages stay English. 390px screenshot of FR Atlas filters on Orgrimmar.
 *
 * Usage: node elite06_playwright.mjs [wikiDir] [chromePath]
 */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { chromium } from 'playwright-core';

const wiki = path.resolve(process.argv[2] || path.resolve(path.dirname(new URL(import.meta.url).pathname), '../../wiki'));
const chrome = process.argv[3] || process.env.CHROME || '/usr/bin/google-chrome';
const SHOT = process.env.ELITE06_SHOT || '/workspace/elite06-atlas-fr-orgrimmar-390.png';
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

async function atlasUi(page) {
  await page.waitForSelector('#wk-atlas-root', { timeout: 20000 });
  await page.waitForFunction(() => {
    const sel = document.getElementById('wk-atlas-zone');
    const filters = document.querySelector('#wk-atlas-root .wk-map-filters');
    return sel && sel.options.length >= 50 && filters && filters.querySelectorAll('label').length >= 10;
  }, { timeout: 20000 });
  return page.evaluate(() => {
    const root = document.getElementById('wk-atlas-root');
    const legend = root.querySelector('.wk-map-filters legend');
    const labels = [...root.querySelectorAll('.wk-map-filters label')].map(l => l.textContent.trim());
    const zoneSel = document.getElementById('wk-atlas-zone');
    const options = [...(zoneSel ? zoneSel.options : [])].map(o => o.textContent.trim());
    const selected = zoneSel && zoneSel.selectedOptions[0] ? zoneSel.selectedOptions[0].textContent.trim() : '';
    const searchPh = (document.getElementById('wk-atlas-q') || {}).placeholder || '';
    const hits = [...root.querySelectorAll('.wk-atlas-hits li, .wk-atlas-hits a, .wk-atlas-hit')].map(n => n.textContent.trim());
    return {
      lang: root.getAttribute('data-lang'),
      legend: legend ? legend.textContent.trim() : '',
      labels,
      options,
      selected,
      searchPh,
      hits,
      path: location.pathname,
      z: new URLSearchParams(location.search).get('z'),
    };
  });
}

const server = await serve(wiki);
const port = server.address().port;
const origin = `http://127.0.0.1:${port}`;
const desktop = { width: 1280, height: 800 };
const mobile = { width: 390, height: 844 };

const browser = await chromium.launch({
  executablePath: chrome, headless: true,
  args: ['--disable-gpu', '--no-sandbox', '--disable-dev-shm-usage'],
});

const failures = [];
function fail(name, msg) { failures.push(`${name}: ${msg}`); console.log('FAIL', name, msg); }
function pass(name, extra) { console.log('PASS', name, extra || ''); }

const FR_LABELS = [
  'Légende et filtres',
  'PNJ (amical, neutre, hostile)',
  'Ville, village, camp',
  'Donneur ou objectif de quête',
  'Créature, rare, élite, boss',
  'Zone / sous-zone',
];
const EN_LABELS = [
  'Legend and filters',
  'NPC (friendly, neutral, hostile)',
  'City, village, camp',
  'Quest giver or objective',
  'Creature, rare, elite, boss',
  'Zone / subzone',
];

{
  const name = 'fr-atlas-orgrimmar-desktop';
  const context = await browser.newContext({ viewport: desktop, locale: 'fr-FR' });
  const page = await context.newPage();
  try {
    await page.goto(origin + '/fr/guides/atlas-mondial/?z=orgrimmar', { waitUntil: 'domcontentloaded', timeout: 45000 });
    const ui = await atlasUi(page);
    const problems = [];
    if (ui.lang !== 'fr') problems.push(`data-lang=${ui.lang}`);
    if (ui.legend !== 'Légende et filtres') problems.push(`legend=${ui.legend}`);
    const blob = [ui.legend, ...ui.labels, ...ui.options].join('\n');
    for (const lab of FR_LABELS) {
      if (lab === 'Légende et filtres' ? ui.legend !== lab : !ui.labels.some(l => l.includes(lab))) {
        problems.push(`missing FR ${lab}`);
      }
    }
    for (const lab of EN_LABELS) {
      if (blob.includes(lab)) problems.push(`EN label leaked on FR: ${lab}`);
    }
    if (!ui.options.includes('Les Tarides')) problems.push('Les Tarides missing from zone list');
    if (!ui.options.includes('Hurlevent')) problems.push('Hurlevent missing from zone list');
    if (ui.options.includes('The Barrens')) problems.push('The Barrens should not appear on FR zone list');
    if (ui.options.includes('Stormwind City')) problems.push('Stormwind City should not appear on FR zone list');
    if (ui.selected !== 'Orgrimmar') problems.push(`selected=${ui.selected}`);
    // Atlas in-page search: official FR place name
    await page.fill('#wk-atlas-q', 'Les Tarides');
    await page.waitForTimeout(300);
    const hitText = await page.evaluate(() => (document.querySelector('#wk-atlas-root')?.innerText || ''));
    if (!/Les Tarides/.test(hitText)) problems.push('search did not show Les Tarides');
    if (problems.length) fail(name, problems.join(' | '));
    else pass(name, `labels=${ui.labels.length} zones=${ui.options.length}`);
  } catch (err) {
    fail(name, err.stack || String(err));
  } finally {
    await context.close();
  }
}

{
  const name = 'en-atlas-orgrimmar-desktop';
  const context = await browser.newContext({ viewport: desktop, locale: 'en-US' });
  const page = await context.newPage();
  try {
    await page.goto(origin + '/en/guides/world-atlas/?z=orgrimmar', { waitUntil: 'domcontentloaded', timeout: 45000 });
    const ui = await atlasUi(page);
    const problems = [];
    if (ui.lang !== 'en') problems.push(`data-lang=${ui.lang}`);
    if (ui.legend !== 'Legend and filters') problems.push(`legend=${ui.legend}`);
    const blob = [ui.legend, ...ui.labels, ...ui.options].join('\n');
    for (const lab of EN_LABELS) {
      if (lab === 'Legend and filters' ? ui.legend !== lab : !ui.labels.some(l => l.includes(lab))) {
        problems.push(`missing EN ${lab}`);
      }
    }
    for (const lab of FR_LABELS) {
      if (blob.includes(lab)) problems.push(`FR label leaked on EN: ${lab}`);
    }
    if (!ui.options.includes('The Barrens')) problems.push('The Barrens missing from EN zone list');
    if (!ui.options.includes('Stormwind City')) problems.push('Stormwind City missing from EN zone list');
    if (ui.options.includes('Les Tarides')) problems.push('Les Tarides should not appear on EN zone list');
    if (ui.options.includes('Hurlevent')) problems.push('Hurlevent should not appear on EN zone list');
    if (ui.selected !== 'Orgrimmar') problems.push(`selected=${ui.selected}`);
    if (problems.length) fail(name, problems.join(' | '));
    else pass(name, `labels=${ui.labels.length} zones=${ui.options.length}`);
  } catch (err) {
    fail(name, err.stack || String(err));
  } finally {
    await context.close();
  }
}

{
  const name = 'fr-atlas-orgrimmar-390';
  const context = await browser.newContext({ viewport: mobile, locale: 'fr-FR' });
  const page = await context.newPage();
  try {
    await page.goto(origin + '/fr/guides/atlas-mondial/?z=orgrimmar&m=npc:6466&q=Gamon', { waitUntil: 'domcontentloaded', timeout: 45000 });
    const ui = await atlasUi(page);
    const problems = [];
    if (ui.legend !== 'Légende et filtres') problems.push(`legend=${ui.legend}`);
    if (!ui.labels.some(l => l.includes('PNJ (amical, neutre, hostile)'))) problems.push('missing FR NPC category');
    if (!ui.options.includes('Les Tarides')) problems.push('Les Tarides missing');
    const blob = [ui.legend, ...ui.labels].join('\n');
    if (blob.includes('Legend and filters') || blob.includes('NPC (friendly, neutral, hostile)')) {
      problems.push('EN labels on 390px FR');
    }
    const tileSrc = await page.getAttribute('#wk-atlas-root .wk-map-tiles img', 'src');
    if (!tileSrc || !tileSrc.includes('/assets/carte/1454/fr/r')) problems.push(`FR tile src=${tileSrc}`);
    // Étape 22 : Gamon a des positions réelles forever-db → des pions, pas de « zone possible ».
    // L'overlay vert ne s'affiche que pour une zone documentée sans pion (inchangé dans wk-atlas.mjs).
    await page.waitForFunction(() => {
      const el = document.querySelector('#wk-atlas-root .wk-map-possible');
      return (el && !el.hidden) || document.querySelectorAll('#wk-atlas-root .wk-pin').length > 0;
    }, { timeout: 20000 });
    const paint = await page.evaluate(() => {
      const el = document.querySelector('#wk-atlas-root .wk-map-possible');
      const st = getComputedStyle(el);
      const card = document.querySelector('.wk-map-card');
      return { bg: st.backgroundColor, hidden: el.hidden, card: card ? card.innerText : '',
               pins: document.querySelectorAll('#wk-atlas-root .wk-pin').length };
    });
    if (paint.pins > 0) {
      if (!paint.hidden) problems.push('possible overlay shown although Gamon has pins');
    } else {
      if (paint.hidden) problems.push('possible overlay hidden');
      if (paint.bg !== 'rgba(40, 200, 90, 0.35)') problems.push(`bg=${paint.bg}`);
    }
    if (!/Gamon/i.test(paint.card || '') && !/se trouve dans cette zone/i.test(paint.card || '')) {
      problems.push(`card=${paint.card}`);
    }
    const map = page.locator('#wk-atlas-root .wk-map-frame');
    await map.scrollIntoViewIfNeeded();
    await page.waitForTimeout(250);
    await page.screenshot({ path: SHOT, fullPage: false });
    if (problems.length) fail(name, problems.join(' | '));
    else pass(name, `shot=${SHOT} bg=${paint.bg}`);
  } catch (err) {
    fail(name, err.stack || String(err));
  } finally {
    await context.close();
  }
}


{
  const name = 'fr-atlas-durotar-390';
  const context = await browser.newContext({ viewport: mobile, locale: 'fr-FR' });
  const page = await context.newPage();
  try {
    await page.goto(origin + '/fr/guides/atlas-mondial/?z=durotar', { waitUntil: 'domcontentloaded', timeout: 45000 });
    const ui = await atlasUi(page);
    const problems = [];
    if (ui.selected !== 'Durotar') problems.push(`selected=${ui.selected}`);
    const tileSrc = await page.getAttribute('#wk-atlas-root .wk-map-tiles img', 'src');
    if (!tileSrc || !tileSrc.includes('/assets/carte/1411/fr/r')) problems.push(`FR tile src=${tileSrc}`);
    // No supposed-area overlay without a documented target that has a zone and no pin.
    const possibleHidden = await page.evaluate(() => {
      const el = document.querySelector('#wk-atlas-root .wk-map-possible');
      return !el || el.hidden;
    });
    if (!possibleHidden) problems.push('possible overlay should stay hidden on a plain zone view');
    const map = page.locator('#wk-atlas-root .wk-map-frame');
    await map.scrollIntoViewIfNeeded();
    await page.waitForTimeout(250);
    const shot = process.env.ELITE06_SHOT_DUROTAR || '/workspace/elite06-atlas-fr-durotar-390.png';
    await page.screenshot({ path: shot, fullPage: false });
    if (problems.length) fail(name, problems.join(' | '));
    else pass(name, `shot=${shot}`);
  } catch (err) {
    fail(name, err.stack || String(err));
  } finally {
    await context.close();
  }
}

{
  const name = 'en-atlas-orgrimmar-tiles-unchanged';
  const context = await browser.newContext({ viewport: desktop, locale: 'en-US' });
  const page = await context.newPage();
  try {
    await page.goto(origin + '/en/guides/world-atlas/?z=orgrimmar&m=npc:6466&q=Gamon', { waitUntil: 'domcontentloaded', timeout: 45000 });
    await atlasUi(page);
    const problems = [];
    const tileSrc = await page.getAttribute('#wk-atlas-root .wk-map-tiles img', 'src');
    if (!tileSrc || tileSrc.includes('/fr/r') || !tileSrc.includes('/assets/carte/1454/r')) {
      problems.push(`EN tile src should stay English art: ${tileSrc}`);
    }
    const paint = await page.evaluate(() => {
      const el = document.querySelector('#wk-atlas-root .wk-map-possible');
      const st = el && !el.hidden ? getComputedStyle(el).backgroundColor : null;
      return { hidden: !el || el.hidden, bg: st };
    });
    const enPins = await page.locator('#wk-atlas-root .wk-pin').count();
    if (enPins > 0) {
      if (!paint.hidden) problems.push('EN possible overlay shown although Gamon has pins');
    } else {
      if (paint.hidden) problems.push('EN possible overlay hidden for Gamon zone fallback');
      if (paint.bg && paint.bg !== 'rgba(40, 200, 90, 0.35)') problems.push(`EN bg=${paint.bg}`);
    }
    if (problems.length) fail(name, problems.join(' | '));
    else pass(name, `src=${tileSrc} bg=${paint.bg}`);
  } catch (err) {
    fail(name, err.stack || String(err));
  } finally {
    await context.close();
  }
}

{
  const name = 'fr-zone-orgrimmar-filters';
  const context = await browser.newContext({ viewport: desktop, locale: 'fr-FR' });
  const page = await context.newPage();
  try {
    // Étape 22 : la fiche de zone est en onglets (Aperçu / Carte / …) et les filtres sont
    // dans une légende repliable. On ouvre l'onglet Carte et la légende, puis on lit le texte.
    await page.goto(origin + '/fr/zones/orgrimmar/#carte-interactive', { waitUntil: 'domcontentloaded', timeout: 45000 });
    await page.waitForTimeout(1200);
    await page.evaluate(() => {
      document.querySelectorAll('details.wk-v13-map-legend').forEach(d => { d.open = true; });
    });
    await page.waitForTimeout(200);
    const text = await page.locator('.wk-map-filters:not(.wk-zb-cats)').first().evaluate(f => {
      // « Afficher » / « Show » est le <summary> de la légende repliable ; le <legend> interne est masqué (hidden).
      const d = f.closest('details');
      const summary = d && d.querySelector('summary') ? d.querySelector('summary').textContent : '';
      return summary + ' ' + f.textContent;
    });
    const problems = [];
    for (const lab of ['Afficher', 'Donneurs de quêtes', 'Fins de quêtes', 'Cibles', 'Objets de quête']) {
      if (!text.includes(lab)) problems.push(`missing ${lab}`);
    }
    for (const lab of ['Show', 'Quest givers', 'Quest turn-ins']) {
      if (text.includes(lab)) problems.push(`EN leaked: ${lab}`);
    }
    if (problems.length) fail(name, problems.join(' | '));
    else pass(name, text.replaceAll('\n', ' | '));
  } catch (err) {
    fail(name, err.stack || String(err));
  } finally {
    await context.close();
  }
}

{
  const name = 'en-zone-orgrimmar-filters';
  const context = await browser.newContext({ viewport: desktop, locale: 'en-US' });
  const page = await context.newPage();
  try {
    // Étape 22 : la fiche de zone est en onglets (Aperçu / Carte / …) et les filtres sont
    // dans une légende repliable. On ouvre l'onglet Carte et la légende, puis on lit le texte.
    await page.goto(origin + '/en/zones/orgrimmar/#carte-interactive', { waitUntil: 'domcontentloaded', timeout: 45000 });
    await page.waitForTimeout(1200);
    await page.evaluate(() => {
      document.querySelectorAll('details.wk-v13-map-legend').forEach(d => { d.open = true; });
    });
    await page.waitForTimeout(200);
    const text = await page.locator('.wk-map-filters:not(.wk-zb-cats)').first().evaluate(f => {
      // « Afficher » / « Show » est le <summary> de la légende repliable ; le <legend> interne est masqué (hidden).
      const d = f.closest('details');
      const summary = d && d.querySelector('summary') ? d.querySelector('summary').textContent : '';
      return summary + ' ' + f.textContent;
    });
    const problems = [];
    for (const lab of ['Show', 'Quest givers', 'Quest turn-ins', 'Targets', 'Quest items']) {
      if (!text.includes(lab)) problems.push(`missing ${lab}`);
    }
    for (const lab of ['Afficher', 'Donneurs de quêtes', 'Fins de quêtes']) {
      if (text.includes(lab)) problems.push(`FR leaked: ${lab}`);
    }
    if (problems.length) fail(name, problems.join(' | '));
    else pass(name, text.replaceAll('\n', ' | '));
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
console.log('ALL ELITE06 PLAYWRIGHT CASES PASSED');
