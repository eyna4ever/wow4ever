/** elite-02: bump cache token, refresh official chrome (header + sidebar counts).
 *  Does not re-render catalog articles or rewrite search-index. */
import {readFile, writeFile, readdir, mkdir} from 'node:fs/promises';
import {existsSync} from 'node:fs';
import {resolve, dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {setCategoryNames, setVisualLinks} from '../lib/pages.mjs';
import {entryPath, categoryPath} from '../lib/articles.mjs';
import {setV2Catalog, setAtlasZones, renderHeader, sideTree, renderHome, renderEncyclopedia, applyLootSheetCounts, encyPath, menuCurrent} from '../lib/v2/render.mjs';
import {SECTIONS, CATEGORY_LABELS} from '../lib/v2/structure.mjs';
import {ENCY_GROUPS, TOOL_PAGES} from '../lib/v2/portal.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const repo = resolve(here, '../..');
const wiki = resolve(repo, 'wiki');
const TOKEN = '491e06';
const PREV = ['491e01', '491mm9b', '491mm9', '491mm8', '491mm7b', '491mm7', '491mm6', '49npc'];

const records = JSON.parse(await readFile(resolve(repo, 'pipeline/data/entries-runtime-v43e.json'), 'utf8'));
const entries = records.filter(e => e.status === 'published');
const atlas = JSON.parse(await readFile(resolve(wiki, 'atlas-data.json'), 'utf8'));
const payloads = JSON.parse(await readFile(resolve(repo, 'pipeline/data/internal/loot/sheet-payloads.json'), 'utf8'));
setAtlasZones(atlas.zones ?? []);
setCategoryNames(Object.entries(CATEGORY_LABELS).map(([id, labels]) => [id, labels.fr, labels.en]));
setVisualLinks(entries);
setV2Catalog(entries);
const extra = applyLootSheetCounts(payloads);
console.log('extra counts', extra);

function prefixFor(rel) {
  const depth = rel.split('/').filter(Boolean).length;
  return depth ? '../'.repeat(depth) : './';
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
function bumpTokens(html) {
  for (const prev of PREV) html = html.replaceAll(`?v=${prev}`, `?v=${TOKEN}`);
  html = html.replaceAll('ui-core.mjs?v=42c', `ui-core.mjs?v=${TOKEN}`);
  return html;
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
function catOf(pageRel, lang) {
  for (const item of SECTIONS.flatMap(section => section.categories)) {
    if (pageRel === categoryPath(item, lang).replace(/\/$/, '') || pageRel.startsWith(categoryPath(item, lang))) {
      return item;
    }
  }
  return '';
}

const written = new Set();
await writeFile(resolve(wiki, 'index.html'), bumpTokens(renderHome('fr', './')));
written.add('index.html');
await writeFile(resolve(wiki, 'fr/index.html'), bumpTokens(renderHome('fr', '../')));
written.add('fr/index.html');
await writeFile(resolve(wiki, 'en/index.html'), bumpTokens(renderHome('en', '../')));
written.add('en/index.html');
for (const lang of ['fr', 'en']) {
  const rel = encyPath(lang);
  const dest = resolve(wiki, rel, 'index.html');
  await mkdir(dirname(dest), {recursive: true});
  await writeFile(dest, bumpTokens(renderEncyclopedia(lang)));
  written.add(`${rel}index.html`.replace(/\/+/g, '/'));
}

let n = 0, sides = 0, headers = 0;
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
      const before = html;
      if (html.includes('class="wk-header')) {
        const upd = replaceHeader(html, pageRel);
        if (upd !== html) headers += 1;
        html = upd;
      }
      if (html.includes('id="v39-side"')) {
        const lang = /<html[^>]*\blang="en"/.test(html) ? 'en' : 'fr';
        const prefix = prefixFor(pageRel);
        const cat = catOf(pageRel, lang);
        const side = sideTree(lang, prefix, cat, '');
        const nxt = html.replace(/<nav class="v39-side\b[\s\S]*?<\/nav>/, side);
        if (nxt !== html) sides += 1;
        html = nxt;
      }
      html = bumpTokens(html);
      if (html !== before) {
        await writeFile(file, html);
        n += 1;
      }
    }
  }
}
await walk(wiki);
console.log(`update-elite02-chrome: wrote homes/ency + ${n} pages (headers ${headers}, sides ${sides})`);
