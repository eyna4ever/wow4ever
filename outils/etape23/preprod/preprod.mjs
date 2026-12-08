/** Préproduction étape 23 : node preprod.mjs <origin> <phase> [contexte persistant]
 * phase = cold | warm | upgrade. Imprime PASS/FAIL par contrôle, captures dans shots/. */
import { chromium } from 'playwright-core';
import fs from 'node:fs';
const origin = process.argv[2];
const phase = process.argv[3];
const profile = process.argv[4];
const CHROME = '/usr/bin/google-chrome';
const SHOTS = new URL('./shots/', import.meta.url).pathname;
const results = [];
const rec = (name, ok, extra = '') => { results.push({ name, ok, extra }); console.log(`${ok ? 'PASS' : 'FAIL'} [${phase}] ${name} ${extra}`); };
const devices = [
  { id: 'desktop', viewport: { width: 1280, height: 860 }, touch: false },
  { id: 'mobile360', viewport: { width: 360, height: 740 }, touch: true },
];
const atlasPath = l => l === 'fr' ? '/fr/guides/atlas-mondial/' : '/en/guides/world-atlas/';
const pinSum = p => p.locator('#wk-atlas-root .wk-pin').evaluateAll(ns => ns.reduce((n, x) => n + (Number(x.textContent) || 1), 0));
const badge = (p, c) => p.locator(`#wk-atlas-root label[data-cat="${c}"] .wk-atlas-count`);
async function poll(p, fn, arg, timeout = 15000) {
  const end = Date.now() + timeout; let last;
  while (Date.now() < end) { try { last = await p.evaluate(fn, arg); if (last) return last; } catch {} await p.waitForTimeout(150); }
  throw new Error('délai dépassé (' + fn.toString().slice(0, 80) + ')');
}
async function waitBadge(p, c, v) {
  await poll(p, ([cat, n]) => { const b = document.querySelector(`#wk-atlas-root label[data-cat="${cat}"] .wk-atlas-count`); return b && !b.closest('label').hidden && b.textContent === n; }, [c, String(v)], 20000);
}
async function run(ctx, lang, dev) {
  const tag = `${lang}-${dev.id}`;
  const p = await ctx.newPage();
  const errs = [];
  const known = new Set();
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error' && /Content Security Policy|Refused/.test(m.text())) { if (/Loading the image 'data:image\/svg\+xml/.test(m.text())) known.add('ornements data: SVG de wk-site.css (préexistant en prod)'); else errs.push('CSP: ' + m.text()); } });
  const shot = async n => p.screenshot({ path: `${SHOTS}${phase}-${tag}-${n}.png` });
  const step = async (name, fn) => { try { const extra = await fn(); rec(`${tag} ${name}`, true, extra || ''); } catch (e) { rec(`${tag} ${name}`, false, (e.message || String(e)).split('\n')[0]); try { await shot('ECHEC-' + name.replace(/\W+/g, '_')); } catch {} } };
  await step('atlas Durotar 497 (264/232/1)', async () => {
    await p.goto(origin + atlasPath(lang) + '?z=durotar', { waitUntil: 'domcontentloaded' });
    await waitBadge(p, 'npc', 264);
    const t = await badge(p, 'treasure').innerText(), q = await badge(p, 'quest').innerText();
    if (t !== '232' || q !== '1') throw new Error(`treasure=${t} quest=${q}`);
    await shot('durotar');
    return `264+${t}+${q}=${264 + Number(t) + Number(q)}`;
  });
  await step('décocher une catégorie retire ses repères', async () => {
    await poll(p, () => document.querySelectorAll('#wk-atlas-root .wk-pin').length > 0, null, 15000);
    const full = await pinSum(p);
    const cb = c => p.locator(`#wk-atlas-root input[data-cat="${c}"]`);
    await cb('treasure').setChecked(false, { force: true });
    await poll(p, n => [...document.querySelectorAll('#wk-atlas-root .wk-pin')].reduce((a, x) => a + (Number(x.textContent) || 1), 0) < n, full, 10000);
    const noTreasure = await pinSum(p);
    for (const c of ['npc', 'quest']) await cb(c).setChecked(false, { force: true });
    await poll(p, () => document.querySelectorAll('#wk-atlas-root .wk-pin').length === 0, null, 10000);
    await shot('filtres-decoches');
    for (const c of ['npc', 'treasure', 'quest']) await cb(c).setChecked(true, { force: true });
    await poll(p, n => [...document.querySelectorAll('#wk-atlas-root .wk-pin')].reduce((a, x) => a + (Number(x.textContent) || 1), 0) === n, full, 10000);
    return `repères ${full} -> sans objets ${noTreasure} -> tout décoché 0 -> ${full}`;
  });
  await step('Île de Zéphras vide', async () => {
    await p.goto(origin + atlasPath(lang) + '?z=ile-de-zephras', { waitUntil: 'domcontentloaded' });
    await p.getByText(lang === 'fr' ? 'Aucun repère documenté dans cette zone.' : 'No documented marker in this zone.', { exact: true }).waitFor({ timeout: 15000 });
    const n = await p.locator('#wk-atlas-root .wk-pin').count();
    if (n !== 0) throw new Error(`pins=${n}`);
    await shot('zephras');
    return '0 repère';
  });
  for (const [label, z, id, fr, en, n] of [['Lardeur/Hogger', 'foret-d-elwynn', 'npc:448', 'Lardeur', 'Hogger', 7], ['Brèchedent/Broken Tooth', 'terres-ingrates', 'npc:2850', 'Brèchedent', 'Broken Tooth', 9]]) {
    await step(`${label} = ${n} positions`, async () => {
      const name = lang === 'fr' ? fr : en;
      await p.goto(origin + atlasPath(lang) + `?z=${z}&m=${encodeURIComponent(id)}&q=${encodeURIComponent(name)}`, { waitUntil: 'domcontentloaded' });
      const rx = lang === 'fr' ? new RegExp(`${name} : ${n} positions`) : new RegExp(`${name}: ${n} positions`);
      await p.getByText(rx).first().waitFor({ timeout: 20000 });
      const c = await pinSum(p);
      if (c !== n) throw new Error(`repères=${c}`);
      await shot(id.replace(':', '-'));
      return `« ${name} », ${c} repères`;
    });
  }
  await step('résultat cliquable + Retour restaure la recherche', async () => {
    const q = lang === 'fr' ? 'Lardeur' : 'Hogger';
    await p.goto(origin + `/${lang}/wiki/`, { waitUntil: 'domcontentloaded' });
    await p.locator('#wk-search-input').fill(q);
    const r = p.locator('.wk-cresults [data-wk-id="npc:448"]').first();
    await r.waitFor({ timeout: 15000 });
    await shot('recherche');
    if (dev.touch) await r.tap({ timeout: 5000 }); else await r.click({ timeout: 5000 });
    await p.waitForURL(u => u.pathname.endsWith(atlasPath(lang)) && u.searchParams.get('m') === 'npc:448', 15000);
    await p.goBack({ waitUntil: 'domcontentloaded' });
    await r.waitFor({ timeout: 15000 });
    const v = await p.locator('#wk-search-input').inputValue();
    if (v !== q) throw new Error(`champ=${v}`);
    await shot('retour');
    return `« ${q} » restauré`;
  });
  await step('jetons 491e38 servis, aucune erreur JS/CSP', async () => {
    await p.goto(origin + `/${lang}/`, { waitUntil: 'load' });
    const html = await p.content();
    if (!html.includes('wk-site.css?v=491e38') || !html.includes('wk-header.js?v=491e38')) throw new Error('jetons absents');
    const js = await p.evaluate(async () => (await (await fetch('/wk-header.js?v=491e38')).text()).includes("SEARCH_V = '491e38'"));
    if (!js) throw new Error('wk-header.js servi sans SEARCH_V 491e38');
    if (errs.length) throw new Error(errs.slice(0, 3).join(' | '));
    return known.size ? 'connu non bloquant : ' + [...known].join(', ') : 'ok';
  });
  await p.close();
}
const browser = profile ? null : await chromium.launch({ executablePath: CHROME, args: ['--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage'] });
for (const dev of devices) for (const lang of ['fr', 'en']) {
  const opts = { viewport: dev.viewport, isMobile: dev.touch, hasTouch: dev.touch, locale: lang === 'fr' ? 'fr-FR' : 'en-GB' };
  const ctx = profile
    ? await chromium.launchPersistentContext(`${profile}-${dev.id}-${lang}`, { ...opts, executablePath: CHROME, args: ['--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage'] })
    : await browser.newContext(opts);
  try { await run(ctx, lang, dev); } finally { await ctx.close(); }
}
if (browser) await browser.close();
const ko = results.filter(r => !r.ok);
fs.writeFileSync(`${SHOTS}../resultats-${phase}.json`, JSON.stringify(results, null, 1));
console.log(`${phase}: ${results.length - ko.length}/${results.length} PASS`);
process.exit(ko.length ? 1 : 0);
