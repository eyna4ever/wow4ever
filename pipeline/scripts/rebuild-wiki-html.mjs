// V49.1 MM07 — generalize the validated Durotar layout to other zone sheets and
// the listed encyclopedia categories via the generator. Entry pages: render via
// lib/v2/render.mjs, then keep the already published <article>. Engine pages
// (atlas, talent builder, leveling) stay in SKIP and only receive chrome/tokens.
import {readFile, writeFile, readdir, mkdir} from 'node:fs/promises';
import {existsSync} from 'node:fs';
import {resolve, dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {setCategoryNames, setVisualLinks} from '../lib/pages.mjs';
import {entryPath, categoryPath} from '../lib/articles.mjs';
import {setV2Catalog, setAtlasZones, renderEntry, renderHome, renderEncyclopedia, renderHeader, sideTree, gamePath, wikiIndexPath, encyPath, menuCurrent} from '../lib/v2/render.mjs';
import {setPilotContext, parsePublishedZone, applyPilotPostprocess, isLayoutEntry} from '../lib/v2/pilot-panels.mjs';
import {SECTIONS, CATEGORY_LABELS, inListing, listingCategory} from '../lib/v2/structure.mjs';
import {ENCY_GROUPS, TOOL_PAGES} from '../lib/v2/portal.mjs';
import {visualFor} from '../lib/visuals.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const pipeline = resolve(here, '..');
const repo = resolve(pipeline, '..');
const wiki = resolve(repo, 'wiki');
const mm02 = resolve('/tmp/wiki-mm02/wiki');
const TOKEN = '491mm9b';
const PREV = '491mm9';
const SKIP = new Set([
  'fr/guides/atlas-mondial',
  'en/guides/world-atlas',
  'fr/guides/simulateur-de-talents',
  'en/guides/talent-builder',
  'fr/guides/generateur-de-leveling',
  'en/guides/leveling-builder'
]);

const records = JSON.parse(await readFile(resolve(pipeline, 'data/entries-runtime-v43e.json'), 'utf8'));
const entries = records.filter(entry => entry.status === 'published');
const atlas = JSON.parse(await readFile(resolve(wiki, 'atlas-data.json'), 'utf8'));
setAtlasZones(atlas.zones ?? []);
setCategoryNames(Object.entries(CATEGORY_LABELS).map(([id, labels]) => [id, labels.fr, labels.en]));
setVisualLinks(entries);
setV2Catalog(entries);
{
  const collectIds = html => new Set([...html.matchAll(/\bid="([^"]+)"/g)].map(m => m[1]));
  const BESTIARY_FILES = {
    kalimdor: {fr: 'fr/creatures/bestiaire-kalimdor/index.html', en: 'en/creatures/bestiary-kalimdor/index.html'},
    'eastern-kingdoms': {fr: 'fr/creatures/bestiaire-royaumes-de-lest/index.html', en: 'en/creatures/bestiary-eastern-kingdoms/index.html'},
    'zephras-isle': {fr: 'fr/creatures/bestiaire-ile-de-zephras/index.html', en: 'en/creatures/bestiary-zephras-isle/index.html'},
    shendralas: {fr: 'fr/creatures/bestiaire-shen-dralas/index.html', en: 'en/creatures/bestiary-shen-dralas/index.html'}
  };
  const bestiaryByContinent = {fr: {}, en: {}};
  for (const [continent, paths] of Object.entries(BESTIARY_FILES)) {
    for (const lang of ['fr', 'en']) {
      const file = resolve(wiki, paths[lang]);
      bestiaryByContinent[lang][continent] = existsSync(file) ? collectIds(await readFile(file, 'utf8')) : new Set();
    }
  }
  let leveling = {zones: [], classes: [], races: [], dungeons: [], professions: [], pvp: []};
  const levelingPath = resolve(wiki, 'leveling-data.json');
  if (existsSync(levelingPath)) leveling = JSON.parse(await readFile(levelingPath, 'utf8'));
  const levelingByEntry = new Map();
  for (const group of ['zones', 'classes', 'races', 'dungeons', 'professions', 'pvp']) {
    for (const row of leveling[group] || []) {
      if (row.entry) levelingByEntry.set(row.entry, row);
    }
  }
  const atlasByEntry = new Map();
  for (const zone of atlas.zones ?? []) {
    const hit = entries.find(entry =>
      (zone.u?.fr && entryPath(entry, 'fr') === zone.u.fr) ||
      (zone.u?.en && entryPath(entry, 'en') === zone.u.en) ||
      entry.id === `forever-zone-${zone.id}`
    );
    if (hit) atlasByEntry.set(hit.id, zone);
  }
  const ctx = {};
  for (const entry of entries.filter(isLayoutEntry)) {
    const az = atlasByEntry.get(entry.id);
    let chunk = null;
    if (az?.chunk) {
      const chunkPath = resolve(wiki, az.chunk);
      if (existsSync(chunkPath)) chunk = JSON.parse(await readFile(chunkPath, 'utf8'));
    }
    const published = {};
    for (const lang of ['fr', 'en']) {
      const dest = resolve(wiki, entryPath(entry, lang), 'index.html');
      if (existsSync(dest)) published[lang] = parsePublishedZone(await readFile(dest, 'utf8'));
    }
    const continent = az?.continent || '';
    const bestiaryIds = {
      fr: bestiaryByContinent.fr[continent] || new Set(),
      en: bestiaryByContinent.en[continent] || new Set()
    };
    const atlasNames = new Set((chunk?.markers || []).map(m => (m.name?.en || m.name?.fr || '').toLowerCase()).filter(Boolean));
    let pinCount = 0;
    if (az?.map) {
      const pinPath = resolve(wiki, `assets/carte/${az.map}/donnees.json`);
      if (existsSync(pinPath)) {
        const data = JSON.parse(await readFile(pinPath, 'utf8'));
        pinCount = (data.pins || []).filter(pin => Number.isFinite(pin.x) && Number.isFinite(pin.y)).length;
      }
    }
    ctx[entry.id] = {
      chunk,
      published,
      bestiaryIds,
      atlasNames,
      atlas: az || null,
      leveling: levelingByEntry.get(entry.id) || null,
      pinCount
    };
  }
  setPilotContext(ctx);
}

const entryPaths = new Set();
for (const lang of ['fr', 'en']) {
  for (const entry of entries) entryPaths.add(entryPath(entry, lang).replace(/\/$/, ''));
}

function prefixFor(rel) {
  const depth = rel.split('/').filter(Boolean).length;
  return depth ? '../'.repeat(depth) : './';
}

function extract(html, re) {
  return html.match(re)?.[0] ?? '';
}

function extractOuterArticle(html) {
  const start = html.search(/<article class="v2-article"/);
  if (start < 0) return '';
  const tag = /<\/?article\b[^>]*>/gi;
  tag.lastIndex = start;
  let depth = 0, match;
  while ((match = tag.exec(html))) {
    if (match[0][1] === '/') {
      depth -= 1;
      if (depth === 0) return html.slice(start, match.index + match[0].length);
    } else depth += 1;
  }
  return '';
}


function syncOutline(html) {
  const article = extractOuterArticle(html);
  if (!article) return html;
  const area = article;
  const items = [...area.matchAll(/<section\b[^>]*\bid="([^"]+)"[\s\S]*?<h2\b[^>]*>([^<]+)<\/h2>/g)]
    .map(match => [match[1], match[2].replace(/<[^>]+>/g, '').trim()]).filter((item, i, all) => all.findIndex(x => x[0] === item[0]) === i);
  if (!items.length) return html;
  const tabLabel = html.includes('lang="en"') ? 'Page sections' : 'Sections de la page';
  const tabs = items.length > 1
    ? `<nav class="v39-tabs" aria-label="${tabLabel}"><ul>${items.map(([id, text]) => `<li><a href="#${id}">${text}</a></li>`).join('')}</ul></nav>`
    : '';
  if (/<nav class="v39-tabs"[\s\S]*?<\/nav>/.test(html)) {
    html = html.replace(/<nav class="v39-tabs"[\s\S]*?<\/nav>/, tabs);
  } else if (tabs) {
    html = html.replace('<article class="v2-article"', `${tabs}<article class="v2-article"`);
  }
  const toc = items.map(([id, text]) => `<li><a href="#${id}"><span>${text}</span></a></li>`).join('');
  if (/<nav class="v2-toc v39-toc"[\s\S]*?<ol>[\s\S]*?<\/ol>/.test(html)) {
    html = html.replace(/(<nav class="v2-toc v39-toc"[\s\S]*?<ol>)[\s\S]*?(<\/ol>)/, `$1${toc}$2`);
  }
  return html;
}

function attachMapAssets(oldHtml, html) {
  if (!oldHtml?.includes('wk-map.css') && !html.includes('id="carte-interactive"')) return html;
  const pre = html.match(/href="((?:\.\.\/)+|\.\/)wk-design\.css/)?.[1] ?? '../../../';
  if ((oldHtml.includes('wk-map.css') || html.includes('id="carte-interactive"')) && !html.includes('wk-map.css')) {
    html = html.replace('</head>', `<link rel="stylesheet" href="${pre}wk-map.css?v=${TOKEN}"></head>`);
  }
  if ((oldHtml.includes('wk-map.js') || html.includes('class="wk-map"')) && !html.includes('wk-map.js')) {
    html = html.replace('</body>', `<script type="module" src="${pre}wk-map.js?v=${TOKEN}"></script></body>`);
  }
  return html;
}

const PREV_TOKENS = [PREV, '491mm7b', '491mm7', '491mm6', '49npc'];
function bumpTokens(html) {
  for (const prev of PREV_TOKENS) html = html.replaceAll(`?v=${prev}`, `?v=${TOKEN}`);
  html = html.replaceAll('wk-map.js?v=43"', `wk-map.js?v=${TOKEN}"`);
  html = html.replaceAll('wk-map.css?v=43"', `wk-map.css?v=${TOKEN}"`);
  html = html.replaceAll('ui-core.mjs?v=42c', `ui-core.mjs?v=${TOKEN}`);
  html = html.replaceAll('ui-core.mjs?v=45mm3', `ui-core.mjs?v=${TOKEN}`);
  return html.replaceAll('content="width=device-width,initial-scale=1"', 'content="width=device-width,initial-scale=1,viewport-fit=cover"');
}

function replaceSide(html, lang, prefix, cat = '', id = '') {
  const side = sideTree(lang, prefix, cat, id);
  if (/<nav class="v39-side\b[\s\S]*?<\/nav>/.test(html)) {
    html = html.replace(/<nav class="v39-side\b[\s\S]*?<\/nav>/, side);
  }
  html = html.replace(
    /<button type="button" class="v39-side-toggle" aria-controls="v39-side" aria-expanded="false" hidden>[\s\S]*?<\/button>/,
    `<button type="button" class="v39-side-toggle" aria-controls="v39-side" aria-expanded="false" hidden><svg class="v2-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/></svg><span>${lang === 'en' ? 'Encyclopedia' : 'Encyclopédie'}</span></button>`
  );
  // Don't invent a new icon if we don't know the icon() path — keep whatever icon the generated sideTree uses.
  // The toggle above may not match icon('list'). Better: if generated toggle exists in a dummy layout...
  return html;
}

const validMatIds = new Set();
async function collectMatIds(dir) {
  if (!existsSync(dir)) return;
  for (const ent of await readdir(dir, {withFileTypes: true})) {
    const p = resolve(dir, ent.name);
    if (ent.isDirectory()) await collectMatIds(p);
    else if (ent.name === 'index.html') {
      const html = await readFile(p, 'utf8');
      for (const m of html.matchAll(/\bid="(mat-[^"]+)"/g)) validMatIds.add(m[1]);
    }
  }
}
await collectMatIds(resolve(wiki, 'fr/metiers'));
await collectMatIds(resolve(wiki, 'en/professions'));

const written = new Set();
let entriesWritten = 0;
for (const lang of ['fr', 'en']) {
  for (const entry of entries) {
    const rel = entryPath(entry, lang).replace(/\/$/, '');
    const dest = resolve(wiki, rel, 'index.html');
    const snap = resolve(mm02, rel, 'index.html');
    const old = existsSync(snap) ? await readFile(snap, 'utf8') : (existsSync(dest) ? await readFile(dest, 'utf8') : '');
    let html = renderEntry(entry, lang);
    const oldArticle = extractOuterArticle(old);
    if (oldArticle) html = html.replace(/<article class="v2-article"[\s\S]*?<\/article>/, oldArticle);
    const oldTitle = extract(old, /<title>[^<]*<\/title>/);
    const oldDesc = extract(old, /<meta name="description" content="[^"]*">/);
    const oldH1 = extract(old, /<h1 id="page-title"[^>]*>[^<]*<\/h1>/);
    if (oldTitle) html = html.replace(/<title>[^<]*<\/title>/, oldTitle);
    if (oldDesc) html = html.replace(/<meta name="description" content="[^"]*">/, oldDesc);
    if (oldH1) html = html.replace(/<h1 id="page-title"[^>]*>[^<]*<\/h1>/, oldH1);
    if (isLayoutEntry(entry)) html = applyPilotPostprocess(html, {validIds: validMatIds, previous: old});
    html = syncOutline(html);
    html = attachMapAssets(old, html);
    await writeFile(dest, html);
    written.add(`${rel}/index.html`);
    entriesWritten += 1;
  }
}


function currentFor(pageRel, lang) {
  const trim = value => value.replace(/\/$/, '');
  if (!pageRel || pageRel === lang) return 'home';
  if (pageRel === trim(encyPath(lang))) return 'ency';
  if (pageRel === trim(categoryPath('guides', lang))) return 'guides';
  if (pageRel === trim(categoryPath('news', lang))) return 'news';
  if (TOOL_PAGES.some(item => trim(item[lang]) === pageRel)) return 'tools';
  for (const item of ENCY_GROUPS) {
    if (pageRel === trim(categoryPath(item.id, lang))) return item.id;
  }
  if (pageRel.startsWith(`${lang}/guides/`)) return 'guides';
  if (pageRel.startsWith(`${lang}/actualites/`) || pageRel.startsWith(`${lang}/news/`)) return 'news';
  return 'ency';
}

function replaceHeader(html, pageRel) {
  const lang = /<html[^>]*\blang="en"/.test(html) ? 'en' : 'fr';
  const prefix = prefixFor(pageRel);
  const switchHref = html.match(/class="wk-lang"[^>]*href="([^"]+)"/)?.[1]
    || html.match(/hreflang="(?:en|fr)"[^>]*href="([^"]+)"/)?.[1]
    || `${prefix}${lang === 'fr' ? 'en' : 'fr'}/`;
  const chrome = renderHeader({lang, prefix, switchHref, current: currentFor(pageRel, lang)});
  const next = html.replace(/<header class="wk-header\b[\s\S]*?<div class="wk-search" id="wk-search"[\s\S]*?<p class="wk-search-all" hidden>[\s\S]*?<\/p>\s*<\/div>\s*<\/div>/, chrome);
  return next === html ? html : next;
}

async function walk(dir, rel = '') {
  for (const ent of await readdir(dir, {withFileTypes: true})) {
    const next = `${rel}${rel ? '/' : ''}${ent.name}`;
    if (ent.isDirectory()) {
      if (ent.name === 'assets' || ent.name.startsWith('.')) continue;
      await walk(resolve(dir, ent.name), next);
    } else if (ent.name === 'index.html' && !written.has(next)) {
      const file = resolve(dir, ent.name);
      let html = await readFile(file, 'utf8');
      const pageRel = next.replace(/\/index\.html$/, '').replace(/^index\.html$/, '');
      if (html.includes('class="wk-header')) html = replaceHeader(html, pageRel);
      if (!SKIP.has(pageRel) && html.includes('id="v39-side"')) {
        const lang = html.includes('lang="en"') ? 'en' : 'fr';
        const prefix = prefixFor(pageRel);
        let cat = '';
        for (const item of SECTIONS.flatMap(section => section.categories)) {
          if (pageRel === categoryPath(item, lang).replace(/\/$/, '')) cat = item;
        }
        const side = sideTree(lang, prefix, cat, '');
        html = html.replace(/<nav class="v39-side\b[\s\S]*?<\/nav>/, side);
        if (html.includes('class="v39-side-toggle"')) {
          const toggle = `<button type="button" class="v39-side-toggle" aria-controls="v39-side" aria-expanded="false" hidden>${side.includes('</p>') ? '' : ''}<span>${lang === 'en' ? 'Encyclopedia' : 'Encyclopédie'}</span></button>`;
          // Use the generated toggle icon by rendering a tiny throwaway: extract from a generated entry? Simpler: reuse first toggle markup from a just-written entry with the right prefix.
        }
        html = html.replace(
          /(<button type="button" class="v39-side-toggle"[^>]*>)([\s\S]*?)(<\/button>)/,
          (_, a, inner, c) => {
            const icon = inner.match(/<svg[\s\S]*?<\/svg>/)?.[0] ?? '';
            const label = lang === 'en' ? 'Encyclopedia' : 'Encyclopédie';
            return `${a}${icon}<span>${label}</span>${c}`;
          }
        );
      }
      html = bumpTokens(html);
      await writeFile(file, html);
    }
  }
}
await writeFile(resolve(wiki, 'index.html'), renderHome('fr', './'));
written.add('index.html');
await writeFile(resolve(wiki, 'fr/index.html'), renderHome('fr', '../'));
written.add('fr/index.html');
await writeFile(resolve(wiki, 'en/index.html'), renderHome('en', '../'));
written.add('en/index.html');
for (const lang of ['fr', 'en']) {
  const rel = encyPath(lang);
  const dest = resolve(wiki, rel, 'index.html');
  await mkdir(dirname(dest), {recursive: true});
  await writeFile(dest, renderEncyclopedia(lang));
  written.add(`${rel}index.html`);
}
const searchPath = resolve(wiki, 'search-index.json');
const index = JSON.parse(await readFile(searchPath, 'utf8'));
const byId = new Map(entries.map(entry => [entry.id, entry]));
const fold = value => String(value ?? '').normalize('NFD').replace(/\p{M}/gu, '').toLocaleLowerCase('en').replace(/\s+/gu, ' ').trim();
const slimText = (searchText, title, description) => {
  const out = {};
  for (const [lang, text] of Object.entries(searchText ?? {})) {
    const base = new Set(fold(`${title?.[lang] ?? ''} ${description?.[lang] ?? ''}`).split(' ').filter(Boolean));
    const extra = [...new Set(fold(text).split(' ').filter(word => word && !base.has(word)))].join(' ');
    if (extra) out[lang] = extra;
  }
  return out;
};
for (const item of index.entries || []) {
  const entry = byId.get(item.id);
  const visual = entry ? visualFor(entry) : null;
  item.thumb = visual ? `assets/art-${visual.file}-640.webp` : `assets/art-${item.category}-640.webp`;
  delete item.sources;
  const slim = slimText(item.searchText, item.title, item.description);
  if (Object.keys(slim).length) item.searchText = slim;
  else delete item.searchText;
}
await writeFile(searchPath, JSON.stringify(index));
await walk(wiki);
console.log(`rebuild-wiki-html: ${entriesWritten} entry pages rendered (articles preserved), homes, encyclopedia pages and search-index written, leftover pages token/nav updated.`);
