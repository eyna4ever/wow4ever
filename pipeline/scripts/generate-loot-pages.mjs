/** Render loot sheets with the official v2 page template (renderWikiPage / crumbs / pageHead / sideTree). */
import {readFile, writeFile, mkdir} from 'node:fs/promises';
import {dirname, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {setCategoryNames, setVisualLinks} from '../lib/pages.mjs';
import {setV2Catalog, setExtraCounts, applyLootSheetCounts, renderWikiPage, renderCrumbs, renderPageHead, menuCurrent, encyPath} from '../lib/v2/render.mjs';
import {categoryPath} from '../lib/articles.mjs';
import {CATEGORY_LABELS} from '../lib/v2/structure.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const repo = resolve(here, '../..');
const wiki = resolve(repo, 'wiki');
const TOKEN_LOOT = '491e02';
const PFX = '../../../';

const esc = value => String(value ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const T = (lang, fr, en) => lang === 'en' ? en : fr;

const KEY_ICO = {
  type: '<path d="M7 4h10l3 5-8 11L4 9z"/><path d="M4 9h16M9.5 4 12 9l2.5-5M12 9v11"/>',
  rank: '<path d="m12 4 2.4 5 5.4.6-4 3.7 1.1 5.4L12 16l-4.9 2.7 1.1-5.4-4-3.7 5.4-.6z"/>',
  level: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
  zone: '<path d="M12 21s6-5.2 6-10a6 6 0 1 0-12 0c0 4.8 6 10 6 10z"/><circle cx="12" cy="11" r="2"/>',
  instance: '<path d="M5 21V10a7 7 0 0 1 14 0v11"/><path d="M9 21v-7a3 3 0 0 1 6 0v7M3 21h18"/>',
  rarity: '<circle cx="12" cy="12" r="8.5"/>',
  slot: '<rect x="5" y="4" width="14" height="16" rx="1.5"/><path d="M8 8h8M8 12h8M8 16h5"/>',
  ilvl: '<path d="M4 20h16M7 16v-5M12 16V7M17 16v-8"/>',
  stats: '<path d="M4 20h16M7 16v-5M12 16V7M17 16v-8"/>'
};
const keyIcon = name => `<svg class="wk-key-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">${KEY_ICO[name] || KEY_ICO.slot}</svg>`;

function figure(kind, prefix, lang) {
  const art = kind === 'item' ? 'art-ar14-items' : 'art-ar13-creatures';
  const jpg = kind === 'item' ? 'art-ar14-items-1280.jpg' : 'art-ar13-creatures-1280.jpg';
  const alt = lang === 'en'
    ? 'Ambience illustration — not a source'
    : 'Illustration d’ambiance — ne constitue pas une source';
  return `<figure class="v39-figure"><picture><source type="image/avif" srcset="${prefix}assets/${art}-480.avif 480w, ${prefix}assets/${art}-960.avif 960w, ${prefix}assets/${art}-1280.avif 1280w" sizes="(min-width: 1221px) 760px, (min-width: 700px) 92vw, 100vw"><source type="image/webp" srcset="${prefix}assets/${art}-640.webp 640w, ${prefix}assets/${art}-1280.webp 1280w" sizes="(min-width: 1221px) 760px, (min-width: 700px) 92vw, 100vw"><img class="v2-img" src="${prefix}assets/${jpg}" width="1280" height="720" alt="${esc(alt)}" fetchpriority="high" decoding="async"></picture><figcaption>${esc(alt)}</figcaption></figure>`;
}

function glanceHtml(rows, lang) {
  if (!rows.length) return '';
  const title = T(lang, 'Données clés', 'Key facts');
  const items = rows.map(r => {
    const label = lang === 'en' ? r.labelEn : r.labelFr;
    const value = lang === 'en' ? r.valueEn : r.valueFr;
    const href = lang === 'en' ? r.hrefEn : r.hrefFr;
    if (!label || !value) return '';
    const body = href
      ? `<a href="${esc(prefixFix(href))}">${esc(value)}</a>`
      : (r.html ? value : esc(value));
    const extra = r.rarity != null ? ` data-q="${esc(r.rarity)}"` : '';
    return `<li>${keyIcon(r.icon || 'slot')}<div class="wk-key-body"${extra}><p class="wk-key-label">${esc(label)}</p><p class="wk-key-value">${body}</p></div></li>`;
  }).filter(Boolean).join('');
  if (!items) return '';
  return `<section class="wk-pilot-card wk-panel-glance" id="donnees-cles" aria-labelledby="donnees-cles-title"><h2 id="donnees-cles-title">${title}</h2><ul class="wk-key-rows">${items}</ul></section>`;
}

function prefixFix(href) {
  if (!href) return href;
  if (href.startsWith('fr/') || href.startsWith('en/') || href.startsWith('assets/')) return PFX + href;
  return href;
}

function miniMap(map, lang, title) {
  if (!map || !map.ui || !map.tiles?.length) return '';
  const heading = T(lang, 'Carte', 'Map');
  const tiles = map.tiles.map(name =>
    `<img src="${PFX}assets/carte/${map.ui}/${name}" alt="" width="256" height="256" loading="lazy" decoding="async">`
  ).join('');
  const cols = Math.max(...map.tiles.map(n => Number((/c(\d+)/.exec(n) || [])[1] || 0))) + 1;
  return `<section class="wk-pilot-card wk-panel-map wk-map-mini" id="carte" aria-labelledby="carte-title"><h2 id="carte-title">${heading}${title ? ` — ${esc(title)}` : ''}</h2><div class="wk-map" data-map="${PFX}assets/carte/${map.ui}/donnees.json" data-lang="${lang}" data-pin-id="${esc(map.pinId)}"><div class="wk-map-frame wk-a-std" role="group" aria-label="${esc(heading)}"><div class="wk-map-tiles wk-g${cols}-std">${tiles}</div></div></div></section>`;
}

function railHtml(lang, cat, rows, hasMap, lootId) {
  const toc = [['donnees-cles', T(lang, 'Données clés', 'Key facts')]];
  if (hasMap) toc.push(['carte', T(lang, 'Carte', 'Map')]);
  toc.push([lootId, lootId === 'obtention' ? T(lang, 'Obtention', 'Sources') : T(lang, 'Butin', 'Loot')]);
  const tocNav = `<nav class="v2-toc v39-toc" aria-labelledby="toc-title"><p id="toc-title" class="v39-box-title">${T(lang, "Sommaire", "Contents")}</p><ol>${toc.map(([id, text]) => `<li><a href="#${id}"><span>${esc(text)}</span></a></li>`).join('')}</ol></nav>`;
  const facts = rows.filter(r => (lang === 'en' ? r.valueEn : r.valueFr)).map(r => {
    const dt = lang === 'en' ? r.labelEn : r.labelFr;
    const dd = lang === 'en' ? r.valueEn : r.valueFr;
    return `<div><dt>${esc(dt)}</dt><dd>${esc(dd)}</dd></div>`;
  }).join('');
  const info = facts
    ? `<section class="v2-infocard v39-infobox" aria-labelledby="info-title"><p id="info-title" class="v39-box-title">${T(lang, 'En résumé', 'At a glance')}</p><dl class="v2-info">${facts}</dl></section>`
    : '';
  const catLabel = lang === 'en' ? (cat === 'items' ? 'Items' : 'Creatures') : (cat === 'items' ? 'Objets' : 'Créatures');
  const catUrl = `${PFX}${categoryPath(cat, lang)}`;
  const head = `<div class="wk-rail-head"><p class="v39-side-title" id="wk-rail-title">${T(lang, 'Sommaire et fiche', 'Contents and entry')}</p></div>`;
  return `<aside class="v2-rail" id="wk-rail">${head}${tocNav}${info}<section class="v2-infocard"><dl class="v2-info"><div><dt>${T(lang, 'Rubrique', 'Section')}</dt><dd><a href="${catUrl}">${esc(catLabel)}</a></dd></div></dl></section></aside>`;
}

function typeIcon(rarity) {
  const q = rarity == null ? 'x' : String(rarity);
  return `<span class="wk-loot-ico wk-sheet-ico" data-q="${esc(q)}" aria-hidden="true"></span>`;
}

async function main() {
  const records = JSON.parse(await readFile(resolve(repo, 'pipeline/data/entries-runtime-v43e.json'), 'utf8'));
  const entries = records.filter(e => e.status === 'published');
  setCategoryNames(Object.entries(CATEGORY_LABELS).map(([id, labels]) => [id, labels.fr, labels.en]));
  setVisualLinks(entries);
  setV2Catalog(entries);
  applyLootSheetCounts(payloads);

  const payloads = JSON.parse(await readFile(resolve(repo, 'pipeline/data/internal/loot/sheet-payloads.json'), 'utf8'));
  let n = 0;
  for (const rec of payloads) {
    for (const lang of ['fr', 'en']) {
      const name = rec.title[lang] || rec.title.en;
      const also = rec.title.fr && rec.title.en && rec.title.fr !== rec.title.en
        ? {lang: lang === 'fr' ? 'en' : 'fr', name: rec.title[lang === 'fr' ? 'en' : 'fr'], hint: lang === 'fr' ? 'Nom en anglais' : 'French name'}
        : null;
      const kicker = rec.cat === 'items' ? T(lang, 'Objets', 'Items') : T(lang, 'Créatures', 'Creatures');
      const chips = (lang === 'en' ? rec.chipsEn : rec.chipsFr) || [];
      const crumbs = renderCrumbs(lang, [
        [T(lang, 'Accueil', 'Home'), `${PFX}${lang}/`],
        [T(lang, 'Encyclopédie', 'Encyclopedia'), `${PFX}${encyPath(lang)}`],
        [kicker, `${PFX}${categoryPath(rec.cat, lang)}`],
        [name, '']
      ]);
      const headBlock = renderPageHead(name, '', kicker, chips, also);
      const ico = rec.kind === 'item' ? `<div class="wk-sheet-lead">${typeIcon(rec.rarity)}</div>` : '';
      const titleBlock = `<div class="wk-title-panel">${ico}${headBlock}${figure(rec.kind, PFX, lang)}</div>`;
      const glance = glanceHtml(rec.glance || [], lang);
      const zoneTitle = rec.zoneTitle ? (lang === 'en' ? rec.zoneTitle.en : (rec.zoneTitle.fr || rec.zoneTitle.en)) : '';
      const map = rec.map ? miniMap(rec.map, lang, zoneTitle) : '';
      const lootId = rec.kind === 'item' ? 'obtention' : 'butin';
      const lootTitle = lootId === 'obtention' ? T(lang, 'Obtention', 'Sources') : T(lang, 'Butin', 'Loot');
      const loot = `<section class="wk-pilot-card wk-panel-loot" id="${lootId}" aria-labelledby="${lootId}-title"><h2 id="${lootId}-title">${lootTitle}</h2><div class="wk-loot" data-loot-${rec.kind === 'item' ? 'item' : 'source'}="${esc(rec.lootKey)}" data-loot-file="${PFX}${esc(rec.lootFile)}" data-prefix="${PFX}"></div></section>`;
      const main = crumbs + titleBlock + `<div class="wk-pilot-panels">${glance}${map}${loot}</div>`;
      const rail = railHtml(lang, rec.cat, rec.glance || [], !!rec.map, lootId);
      const url = rec.urls[lang];
      const alt = rec.urls[lang === 'fr' ? 'en' : 'fr'];
      const desc = rec.desc[lang] || rec.desc.en || '';
      const html = renderWikiPage({
        lang, prefix: PFX, title: name, description: desc,
        switchHref: PFX + alt, current: menuCurrent(rec.cat), bodyClass: 'wk-pilot-zone',
        cat: rec.cat, id: rec.entryId, main, rail,
        head: `<link rel="stylesheet" href="${PFX}wk-loot.css?v=${TOKEN_LOOT}">` +
          (rec.map ? `<link rel="stylesheet" href="${PFX}wk-map.css?v=${TOKEN_LOOT}">` : ''),
        tail: `\n<script type="module" src="${PFX}wk-loot.mjs?v=${TOKEN_LOOT}"></script>` +
          (rec.map ? `<script type="module" src="${PFX}wk-map.js?v=${TOKEN_LOOT}"></script>` : '')
      });
      const dest = resolve(wiki, url, 'index.html');
      await mkdir(dirname(dest), {recursive: true});
      await writeFile(dest, html);
      n++;
    }
  }
  console.log(`generate-loot-pages: ${n} pages from ${payloads.length} entities`);
}

main().catch(err => { console.error(err); process.exit(1); });
