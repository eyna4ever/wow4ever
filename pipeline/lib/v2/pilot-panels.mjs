/**
 * V49.1 MM07 — shared centre panels and hero slot for zone sheets and
 * the listed encyclopedia categories. Panels are omitted when the
 * corresponding documented data is missing. No invented illustrations.
 */
import {readFileSync} from 'node:fs';
import {ART_LABEL} from '../pages.mjs';
import {visualFor} from '../visuals.mjs';
import {entryPath} from '../articles.mjs';
import {entityDestinations, entityLinkHtml, atlasHref, bestiaryHref, rewriteMissingHashes, PILOT_ASSOCIATED} from './relations.mjs';
import {GROUP_LABELS} from '../v39/nav.mjs';

const ZONE_IMAGES = JSON.parse(readFileSync(new URL('../../data/zone-images.json', import.meta.url), 'utf8'));

const esc = value => String(value ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const T = (lang, fr, en) => lang === 'en' ? en : fr;
const ico = d => `<svg class="wk-key-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
const ICO = {
  continent: ico('<path d="m3 19 6-11 4 6 3-4 5 9z"/><path d="M14.5 6.5a1.6 1.6 0 1 0 0-.1"/>'),
  type: ico('<rect x="5" y="4" width="14" height="16" rx="1.5"/><path d="M8 8h8M8 12h8M8 16h5"/>'),
  level: ico('<path d="M5 19h14M7 19V9l5-5 5 5v10"/><path d="M10 19v-5h4v5"/>'),
  flight: ico('<path d="M4 13c3-1 5-5 8-5 2 0 3 1 4 3l4-1-2 5H9l-5 3z"/>'),
  faction: ico('<path d="M6 21V4l9 5-9 5"/>'),
  npc: ico('<circle cx="12" cy="8" r="3.2"/><path d="M5 20c.8-4 3.6-6.2 7-6.2s6.2 2.2 7 6.2"/>'),
  quest: ico('<path d="M7 4h8l2 2v14H7z"/><path d="M9 10h6M9 14h4"/>'),
  pin: ico('<path d="M12 21s6-5.2 6-10a6 6 0 1 0-12 0c0 4.8 6 10 6 10z"/><circle cx="12" cy="11" r="2"/>')
};
const pill = lang => `<span class="status-pill is-draft">${T(lang, 'à confirmer', 'to be confirmed')}</span>`;

export const LAYOUT_CATEGORIES = new Set([
  'zones', 'classes', 'races', 'creatures', 'quests', 'items', 'professions', 'instances', 'pvp', 'guides'
]);
export const isLayoutEntry = entry => LAYOUT_CATEGORIES.has(entry?.category);
export const isZoneSheet = entry => entry?.category === 'zones' && String(entry?.id || '').startsWith('forever-zone-');
/** Backward-compatible alias: MM07 applies the layout to every targeted category. */
export const isPilotEntry = isLayoutEntry;

export const PILOT_PANORAMA = {
  'forever-zone-durotar': {asset: 'durotar-panorama', widths: [640, 1024, 1280], width: 1280, height: 720}
};

/** @type {Map<string, object>} */
let PILOT_CTX = new Map();
export function setPilotContext(entries) {
  PILOT_CTX = new Map(Object.entries(entries ?? {}));
}
const ctxOf = entry => PILOT_CTX.get(entry?.id) ?? null;

export function zonesWithoutIllustration(entries) {
  return (entries || []).filter(entry => isZoneSheet(entry) && !PILOT_PANORAMA[entry.id] && !ZONE_IMAGES[entry.id]);
}

const HERO_SIZES = '(min-width: 1221px) 760px, (min-width: 700px) 92vw, 100vw';

export function pilotFigure(entry, prefix, lang) {
  return layoutFigure(entry, prefix, lang);
}

/** Hero for a layout page: authorised panorama, official game image, or a neutral fallback for zone sheets without art. Returns '' so the caller can use the entry's own article/category illustration. */
export function layoutFigure(entry, prefix, lang) {
  const pano = PILOT_PANORAMA[entry?.id];
  if (pano) {
    const base = `${prefix}assets/${pano.asset}`;
    const srcset = kind => pano.widths.map(w => `${base}-${w}.${kind} ${w}w`).join(', ');
    const alt = T(lang, `Illustration d’ambiance de ${entry.title.fr} — ne constitue pas une source`, `Ambiance illustration of ${entry.title.en} — not a source`);
    return `<figure class="v39-figure wk-pilot-pano"><picture><source type="image/avif" srcset="${srcset('avif')}" sizes="${HERO_SIZES}"><img class="v2-img" src="${base}-1024.webp" srcset="${srcset('webp')}" sizes="${HERO_SIZES}" width="${pano.width}" height="${pano.height}" alt="${esc(alt)}" fetchpriority="high" decoding="async"></picture><figcaption>${esc(ART_LABEL[lang])}</figcaption></figure>`;
  }
  const img = ZONE_IMAGES[entry?.id];
  if (img) {
    const base = `${prefix}assets/${img.asset}`;
    const name = entry.title?.[lang] ?? entry.title?.fr ?? '';
    const alt = T(lang, `Image du jeu World of Warcraft: Forever — ${name}`, `World of Warcraft: Forever game image — ${name}`);
    return `<figure class="v39-figure is-game wk-pilot-hero"><picture><source type="image/avif" srcset="${base}-640.avif 640w, ${base}-1024.avif 1024w" sizes="${HERO_SIZES}"><img class="v2-img" src="${base}-1024.webp" srcset="${base}-640.webp 640w, ${base}-1024.webp 1024w" sizes="${HERO_SIZES}" width="${img.width}" height="${img.height}" alt="${esc(alt)}" fetchpriority="high" decoding="async"></picture>`
      + `<figcaption><span>${T(lang, 'Image du jeu © Blizzard Entertainment', 'Game image © Blizzard Entertainment')}</span> <span class="v39-credit"><a href="${esc(img.source)}" rel="noopener" target="_blank">${T(lang, 'source de l’image', 'image source')}</a></span></figcaption></figure>`;
  }
  if (visualFor(entry)) return '';
  if (isZoneSheet(entry)) {
    return `<figure class="v39-figure wk-pilot-fallback" aria-hidden="true"><div class="wk-pilot-fallback-art" role="presentation"></div></figure>`;
  }
  return '';
}

function extractById(html, id) {
  const start = html.search(new RegExp(`<section\\b[^>]*\\bid="${id}"`));
  if (start < 0) return '';
  return sliceEl(html, start);
}
function sliceEl(html, start) {
  const tag = html.slice(start).match(/^<(\w+)/)?.[1];
  if (!tag) return '';
  const re = new RegExp(`<${tag}\\b|</${tag}>`, 'g');
  re.lastIndex = start;
  let depth = 0, m;
  while ((m = re.exec(html))) {
    if (m[0].startsWith(`</`)) {
      depth -= 1;
      if (depth === 0) return html.slice(start, m.index + m[0].length);
    } else depth += 1;
  }
  return '';
}
function textOf(html) {
  return String(html ?? '').replace(/<[^>]+>/g, ' ').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&#x27;|&apos;/g, "'").replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/\s+/g, ' ').trim();
}

export function parsePublishedZone(html) {
  const enBref = extractById(html, 'en-bref');
  const leadHtml = enBref.replace(/^<section[^>]*>/, '').replace(/<h2\b[^>]*>[\s\S]*?<\/h2>/, '').replace(/<\/section>\s*$/, '').trim();
  const pnj = extractById(html, 'pnj-ou-les-trouver');
  const directory = new Map();
  for (const m of pnj.matchAll(/<li id="(r-[^"]+)">([\s\S]*?)<\/li>/g)) {
    directory.set(m[1], {id: m[1], html: m[2], text: textOf(m[2])});
  }
  for (const m of pnj.matchAll(/<details class="v42-vendor" id="(r-[^"]+)"[\s\S]*?<summary>([\s\S]*?)<\/summary>/g)) {
    directory.set(m[1], {id: m[1], html: m[2], text: textOf(m[2]), vendor: true});
  }
  for (const m of pnj.matchAll(/<tr id="(r-[^"]+)">([\s\S]*?)<\/tr>/g)) {
    const cells = [...m[2].matchAll(/<t[hd][^>]*>([\s\S]*?)<\/t[hd]>/g)].map(c => textOf(c[1]));
    directory.set(m[1], {id: m[1], html: m[2], text: cells[0] ?? textOf(m[2]), cells, questNpc: true});
  }
  const quests = [];
  const qsec = extractById(html, 'quetes-liste');
  for (const row of qsec.matchAll(/<tr id="(r-[^"]+)">([\s\S]*?)<\/tr>/g)) {
    const cells = [...row[2].matchAll(/<t[hd][^>]*>([\s\S]*?)<\/t[hd]>/g)].map(c => textOf(c[1]));
    if (cells.length >= 4) {
      quests.push({
        id: row[1],
        name: cells[0],
        level: cells[1],
        required: cells[2],
        faction: cells[3],
        giver: cells[4] ?? '',
        turnin: cells[5] ?? '',
        prereq: cells[6] ?? '',
        next: cells[7] ?? ''
      });
    }
  }
  const ids = new Set([...html.matchAll(/\bid="([^"]+)"/g)].map(m => m[1]));
  return {leadHtml, directory, quests, hasMap: html.includes('class="wk-map"'), ids};
}

function startQuests(quests) {
  const levelNum = value => {
    const n = String(value ?? '').match(/^(\d+)/);
    return n ? Number(n[1]) : 99;
  };
  const none = value => !value || value === '—' || value === '-';
  return quests.filter(q => {
    const req = levelNum(q.required);
    const lvl = levelNum(q.level);
    return req === 1 && lvl <= 2;
  });
}

function slugId(name) {
  return 'r-' + String(name).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
}
function findDirectory(directory, name) {
  const slug = slugId(name);
  if (directory.has(slug)) return directory.get(slug);
  const want = name.replace(/\s+/g, ' ').trim().toLowerCase();
  for (const item of directory.values()) {
    const head = (item.cells?.[0] ?? item.text).split('—')[0].split('·')[0].trim().toLowerCase();
    if (head === want) return item;
  }
  return null;
}

function uniquePois(chunk) {
  const out = [];
  const seen = new Set();
  for (const m of chunk?.markers ?? []) {
    if (m.kind !== 'object') continue;
    const name = m.name?.en || m.name?.fr || m.id;
    const loc = m.locations?.[0] ?? {};
    const stem = String(name).toLowerCase().replace(/s+$/, '');
    const key = `${stem}|${loc.x}|${loc.y}`;
    if (seen.has(key)) continue;
    seen.add(key);
    out.push({
      id: m.id,
      nameEn: m.name?.en || name,
      nameFr: m.name?.fr || '',
      category: m.subcategory || m.category || 'object',
      x: loc.x,
      y: loc.y,
      thirdParty: m.source?.origin === 'third-party' || m.status === 'estimated'
    });
  }
  return out;
}

function collectFactRows(entry, lang, facts) {
  const na = T(lang, 'non documenté', 'not documented');
  const rows = [];
  const add = row => { if (row && row.value) rows.push(row); };
  if (facts.rows) {
    for (const row of facts.rows) add(row);
  } else {
    add({icon: 'continent', label: T(lang, 'Continent', 'Continent'), value: facts.continent || (facts.hideUnknown ? '' : na), confirmed: true});
    add({icon: 'type', label: T(lang, 'Type', 'Type'), value: facts.type || T(lang, 'Zone', 'Zone'), confirmed: true});
    add({icon: 'level', label: T(lang, 'Niveau requis', 'Required level'), value: facts.level || (facts.hideUnknown ? '' : na), confirmed: true, unknown: !facts.level});
    add({icon: 'flight', label: T(lang, 'Points de vol', 'Flight points'), value: facts.hideUnknown ? '' : na, confirmed: true, unknown: true});
    add({icon: 'faction', label: T(lang, 'Faction', 'Faction'), value: facts.faction || (facts.hideUnknown ? '' : na), confirmed: true, unknown: !facts.faction});
  }
  for (const row of facts.extraRows || []) add(row);
  if (facts.npcShort || facts.npcFull) {
    const bits = [];
    if (facts.npcShort) bits.push(T(lang, `${facts.npcShort} (liste utile)`, `${facts.npcShort} (useful list)`));
    if (facts.npcFull) bits.push(T(lang, `${facts.npcFull} (répertoire)`, `${facts.npcFull} (directory)`));
    rows.push({icon: 'npc', label: T(lang, 'PNJ recensés', 'Listed NPCs'), value: bits.join(' · '), draft: true, href: '#pnj-ou-les-trouver'});
  }
  if (facts.questCount) {
    const extra = facts.questSplit ? ` — ${facts.questSplit}` : '';
    rows.push({icon: 'quest', label: T(lang, 'Quêtes', 'Quests'), value: `${facts.questCount}${extra}`, draft: true, href: '#quetes-liste'});
  }
  return rows;
}
function isGlanceRow(row, lang) {
  const labels = lang === 'en'
    ? ['In-game use', 'How to obtain', 'Required level', 'Zone level', 'Location', 'Coordinates']
    : ['Utilisation en jeu', 'Comment l’obtenir', 'Niveau requis', 'Niveau de zone', 'Localisation', 'Coordonnées'];
  return labels.includes(row.label);
}
function renderFactList(rows, lang) {
  if (!rows.length) return '';
  return `<ul class="wk-key-rows">${rows.map(row => {
    const val = row.href ? `<a href="${esc(row.href)}">${esc(row.value)}</a>` : esc(row.value);
    const mark = row.draft ? ` ${pill(lang)}` : '';
    return `<li>${ICO[row.icon] ?? ICO.type}<div class="wk-key-body"><p class="wk-key-label">${esc(row.label)}</p><p class="wk-key-value">${val}${mark}</p></div></li>`;
  }).join('')}</ul>`;
}
function keyRows(entry, lang, facts, mode = 'all') {
  const rows = collectFactRows(entry, lang, facts);
  const selected = mode === 'glance' ? rows.filter(row => isGlanceRow(row, lang))
    : mode === 'rest' ? rows.filter(row => !isGlanceRow(row, lang))
    : rows;
  return renderFactList(selected, lang);
}

function notableNpcs(pub, lang, start) {
  const givers = [];
  const seen = new Set();
  const addName = (name, extra) => {
    const clean = String(name ?? '').replace(/\s+\(.+\)$/, '').trim();
    if (!clean || clean === '—' || seen.has(clean.toLowerCase())) return;
    seen.add(clean.toLowerCase());
    const hit = findDirectory(pub.directory, clean);
    givers.push({name: clean, href: hit ? `#${hit.id}` : null, detail: extra || (hit?.cells ? hit.cells.slice(2, 4).filter(Boolean).join(' · ') : hit?.text || ''), thirdParty: true});
  };
  for (const q of start) if (q.giver) addName(q.giver, T(lang, `Quête : ${q.name}`, `Quest: ${q.name}`));
  return givers;
}

function atlasNameSet(chunk) {
  const names = new Set();
  for (const m of chunk?.markers ?? []) {
    const n = m.name?.en || m.name?.fr;
    if (n) names.add(n.toLowerCase());
  }
  return names;
}
function destsFor(name, {inPageId, bestiaryIds, atlasNames, prefix, lang, zoneId, sheetHref, continent}) {
  const bestiaryId = bestiaryIds?.has(slugId(name)) ? slugId(name) : (inPageId && bestiaryIds?.has(inPageId) ? inPageId : '');
  return entityDestinations({
    name,
    sheetHref,
    inPageId,
    bestiaryId,
    hasAtlasMarker: atlasNames?.has(String(name).toLowerCase()) || false,
    prefix, lang, zoneId, continent
  });
}
function panelList(items, lang) {
  if (!items.length) return '';
  return `<ul class="wk-pilot-list">${items.map(item => {
    const name = item.nameHtml || (item.href ? `<a href="${esc(item.href)}">${esc(item.name)}</a>` : esc(item.name));
    const meta = [item.detail, item.coords].filter(Boolean).map(v => esc(v)).join(' · ');
    const mark = item.thirdParty && !item.nameHtml ? ` ${pill(lang)}` : '';
    return `<li><div class="wk-pilot-item"><p class="wk-pilot-name">${name}</p>${meta ? `<p class="wk-pilot-meta">${meta}</p>` : ''}${mark}</div></li>`;
  }).join('')}</ul>`;
}

export function pilotAssociatedItems(entry, lang, prefix, own = [], byId = new Map()) {
  const list = [];
  const seen = new Set();
  const add = (item, hash = '') => {
    if (!item || seen.has(item.id)) return;
    seen.add(item.id);
    list.push({
      ...item,
      href: `${prefix}${entryPath(item, lang)}${hash ? `#${hash}` : ''}`
    });
  };
  for (const item of own) add(item);
  for (const extra of (PILOT_ASSOCIATED[entry?.id] ?? [])) {
    add(byId.get(extra.id), extra.hash);
  }
  return list;
}

function zonePanel(id, title, inner, cls = '') {
  if (!inner) return '';
  return `<section class="wk-pilot-card${cls ? ` ${cls}` : ''}" id="${id}" aria-labelledby="${id}-title"><h2 id="${id}-title">${esc(title)}</h2>${inner}</section>`;
}


function sectionLink(entry, lang, tests) {
  for (const section of entry?.article?.sections ?? []) {
    const titles = [section.id, section.title?.fr, section.title?.en].map(v => String(v || '').toLowerCase());
    if (tests.some(test => titles.some(title => test.test(title)))) {
      const name = section.title?.[lang] || section.title?.fr || section.title?.en || section.id;
      return {id: section.id, name};
    }
  }
  return null;
}

function originBadge(entry, lang) {
  const gv = String(entry?.gameVersion || '');
  if (/Forever/i.test(gv)) return T(lang, 'Documenté pour WoW: Forever', 'Documented for WoW: Forever');
  if (gv) return T(lang, 'Version du jeu indiquée dans les sources', 'Game version given in the sources');
  return '';
}

function verificationDate(entry) {
  return entry?.review?.at || '';
}

function glanceExtras(entry, lang, ctx, pub) {
  const nd = T(lang, 'non documenté', 'not documented');
  const useSec = sectionLink(entry, lang, [/utilisat/i, /in-game use/i, /\busage\b/i, /en jeu/i]);
  const obtSec = sectionLink(entry, lang, [/obtention/i, /acquisition/i, /ways to get/i, /comment (l['’])?obtenir/i, /moyens d/i]);
  const locSec = sectionLink(entry, lang, [/emplacement/i, /localisation/i, /location/i, /acc[eè]s, niveaux/i]);
  const pinCount = ctx?.pinCount;
  const hasMap = Boolean(pub?.hasMap || (ctx?.atlas?.map && pinCount == null) || (pinCount != null && pinCount > 0));
  const rows = [];
  rows.push(useSec
    ? {icon: 'type', label: T(lang, 'Utilisation en jeu', 'In-game use'), value: T(lang, 'Voir la section « %s »', 'See the “%s” section').replace('%s', useSec.name), href: `#${useSec.id}`, confirmed: true}
    : {icon: 'type', label: T(lang, 'Utilisation en jeu', 'In-game use'), value: nd, confirmed: true, unknown: true});
  rows.push(obtSec
    ? {icon: 'quest', label: T(lang, 'Comment l’obtenir', 'How to obtain'), value: T(lang, 'Voir la section « %s »', 'See the “%s” section').replace('%s', obtSec.name), href: `#${obtSec.id}`, confirmed: true}
    : {icon: 'quest', label: T(lang, 'Comment l’obtenir', 'How to obtain'), value: nd, confirmed: true, unknown: true});
  if (locSec) {
    rows.push({icon: 'continent', label: T(lang, 'Localisation', 'Location'), value: T(lang, 'Voir la section « %s »', 'See the “%s” section').replace('%s', locSec.name), href: `#${locSec.id}`, confirmed: true});
  } else if (isZoneSheet(entry)) {
    const bits = [entry.title?.[lang], continentLabelOf(ctx, lang)].filter(Boolean).join(' · ');
    rows.push({icon: 'continent', label: T(lang, 'Localisation', 'Location'), value: bits || nd, confirmed: Boolean(bits), unknown: !bits});
  } else {
    rows.push({icon: 'continent', label: T(lang, 'Localisation', 'Location'), value: nd, confirmed: true, unknown: true});
  }
  if (pinCount > 0) {
    rows.push({icon: 'pin', label: T(lang, 'Coordonnées', 'Coordinates'), value: T(lang, `${pinCount} repères documentés — voir la carte`, `${pinCount} documented markers — see the map`), href: '#carte-interactive', confirmed: true});
  } else {
    rows.push({icon: 'pin', label: T(lang, 'Coordonnées', 'Coordinates'), value: nd, confirmed: true, unknown: true});
  }
  const verified = verificationDate(entry);
  const srcN = (entry.sources || []).length;
  const srcLabel = srcN
    ? (verified
      ? T(lang, `${srcN} source${srcN > 1 ? 's' : ''} · dernière vérification le ${String(verified).slice(0, 10)}`, `${srcN} source${srcN > 1 ? 's' : ''} · last verified ${String(verified).slice(0, 10)}`)
      : T(lang, `${srcN} source${srcN > 1 ? 's' : ''}`, `${srcN} source${srcN > 1 ? 's' : ''}`))
    : nd;
  rows.push({icon: 'type', label: T(lang, 'Sources et vérification', 'Sources and verification'), value: srcLabel, href: srcN ? '#sources' : '', confirmed: Boolean(srcN), unknown: !srcN});
  const origin = originBadge(entry, lang);
  if (origin) rows.push({icon: 'faction', label: T(lang, 'Périmètre', 'Scope'), value: origin, confirmed: true});
  return rows;
}

function continentLabelOf(ctx, lang) {
  const id = ctx?.atlas?.continent;
  if (!id) return '';
  return GROUP_LABELS[id]?.[lang] || '';
}

function zoneFacts(entry, lang, pub, ctx) {
  const leveling = ctx?.leveling;
  const official = leveling?.official;
  const level = Array.isArray(official) && official.length === 2
    ? `${official[0]}–${official[1]}`
    : '';
  const type = ctx?.atlas?.capital || leveling?.capital
    ? T(lang, 'Capitale', 'Capital')
    : T(lang, 'Zone', 'Zone');
  const quests = pub.quests ?? [];
  let questSplit = '';
  if (quests.length) {
    const fac = {a: 0, h: 0, b: 0};
    for (const q of quests) {
      const f = String(q.faction || '').trim().toLowerCase();
      if (f === 'alliance' || f === 'a') fac.a += 1;
      else if (f === 'horde' || f === 'h') fac.h += 1;
      else fac.b += 1;
    }
    questSplit = T(
      lang,
      `${fac.a} Alliance, ${fac.h} Horde, ${fac.b} les deux (index bêta)`,
      `${fac.a} Alliance, ${fac.h} Horde, ${fac.b} both (beta index)`
    );
  }
  return {
    continent: continentLabelOf(ctx, lang),
    type,
    level,
    npcFull: pub.directory?.size || 0,
    questCount: quests.length,
    questSplit,
    extraRows: glanceExtras(entry, lang, ctx, pub)
  };
}

function genericFacts(entry, lang, ctx) {
  const rows = [];
  const leveling = ctx?.leveling;
  const cat = entry.category;
  const typeLabel = {
    classes: T(lang, 'Classe', 'Class'),
    races: T(lang, 'Race', 'Race'),
    creatures: T(lang, 'Créatures', 'Creatures'),
    quests: T(lang, 'Quêtes', 'Quests'),
    items: T(lang, 'Objets', 'Items'),
    professions: T(lang, 'Métier', 'Profession'),
    instances: T(lang, 'Donjon ou raid', 'Dungeon or raid'),
    pvp: T(lang, 'JcJ', 'PvP'),
    guides: T(lang, 'Guide', 'Guide'),
    zones: T(lang, 'Zones', 'Zones')
  }[cat];
  if (typeLabel) rows.push({icon: 'type', label: T(lang, 'Type', 'Type'), value: typeLabel, confirmed: true});
  if (leveling?.faction) {
    const fac = String(leveling.faction);
    const label = fac === 'horde' ? T(lang, 'Horde', 'Horde') : fac === 'alliance' ? T(lang, 'Alliance', 'Alliance') : fac;
    rows.push({icon: 'faction', label: T(lang, 'Faction', 'Faction'), value: label, confirmed: true});
  }
  if (Array.isArray(leveling?.specs) && leveling.specs.length) {
    rows.push({
      icon: 'type',
      label: T(lang, 'Spécialisations', 'Specializations'),
      value: leveling.specs.map(s => lang === 'en' ? (s.e || s.f) : (s.f || s.e)).filter(Boolean).join(' · '),
      confirmed: true
    });
  }
  if (Array.isArray(leveling?.levels) && leveling.levels.length === 2) {
    rows.push({icon: 'level', label: T(lang, 'Niveaux', 'Levels'), value: `${leveling.levels[0]}–${leveling.levels[1]}`, confirmed: true});
  }
  if (leveling?.players) rows.push({icon: 'npc', label: T(lang, 'Joueurs', 'Players'), value: String(leveling.players), confirmed: true});
  if (leveling?.kind) {
    const kinds = {
      'primary-crafting': T(lang, 'Métier principal (artisanat)', 'Primary profession (crafting)'),
      'primary-gathering': T(lang, 'Métier principal (récolte)', 'Primary profession (gathering)'),
      secondary: T(lang, 'Métier secondaire', 'Secondary profession')
    };
    rows.push({icon: 'type', label: T(lang, 'Catégorie', 'Category'), value: kinds[leveling.kind] || leveling.kind, confirmed: true});
  }
  return {rows: rows.concat(glanceExtras(entry, lang, ctx, ctx?.published?.[lang] ?? ctx?.published?.fr ?? {}))};
}

function renderZonePanels(entry, lang, prefix, related, ctx) {
  const pub = ctx?.published?.[lang] ?? ctx?.published?.fr ?? {directory: new Map(), quests: [], leadHtml: ''};
  const chunk = ctx?.chunk ?? null;
  const zoneId = ctx?.atlas?.id || chunk?.zone || '';
  const continent = ctx?.atlas?.continent || '';
  const facts = zoneFacts(entry, lang, pub, ctx);
  const start = startQuests(pub.quests ?? []);
  const pois = uniquePois(chunk);
  const npcs = notableNpcs(pub, lang, start);
  const bestiaryIds = ctx?.bestiaryIds?.[lang] ?? ctx?.bestiaryIds?.fr ?? new Set();
  const atlasNames = ctx?.atlasNames ?? atlasNameSet(chunk);
  const ids = pub.ids ?? new Set();
  const relOpts = {bestiaryIds, atlasNames, prefix, lang, zoneId, continent};
  const name = entry.title?.[lang] ?? entry.title?.fr ?? '';

  const presentationInner = `<div class="wk-pilot-lead">${pub.leadHtml || `<p>${esc(entry.description?.[lang] ?? '')}</p>`}</div>`;
  const mapInner = zoneId
    ? `<div class="wk-pilot-map-slot"></div><p class="wk-pilot-map-link"><a class="wk-atlas-link" href="${esc(atlasHref(prefix, lang, zoneId))}">${T(lang, 'Ouvrir dans World Atlas', 'Open in World Atlas')} <span aria-hidden="true">→</span></a></p>`
    : '';
  const poiNote = `<p class="wk-pilot-note">${T(lang, 'Objets et trésors recensés sur la carte de zone (noms en anglais : traduction française non indiquée). Positions estimées, base tierce.', 'Objects and treasures listed on the zone map (English names: no French translation given). Estimated positions, third-party data.')} ${pill(lang)}</p>`;
  const poiItems = pois.map(p => {
    const label = p.nameFr || p.nameEn;
    return {
      name: label,
      nameHtml: entityLinkHtml(label, destsFor(p.nameEn, {...relOpts, inPageId: ''}), {thirdParty: p.thirdParty, lang}),
      detail: [p.nameFr ? p.nameEn : '', p.category === 'chest' ? T(lang, 'coffre', 'chest') : T(lang, 'objet', 'object'), (p.x != null && p.y != null) ? `${p.x}, ${p.y}` : ''].filter(Boolean).join(' · '),
      thirdParty: p.thirdParty
    };
  });
  const zoneAnchor = zoneId && bestiaryIds.has(zoneId) ? zoneId : '';
  const bestiaryZone = zoneAnchor ? bestiaryHref(prefix, lang, zoneAnchor, continent) : bestiaryHref(prefix, lang, '', continent);
  const npcMore = [
    pub.directory?.size ? `<a href="#pnj-ou-les-trouver">${T(lang, 'Voir le répertoire complet', 'See the full directory')}</a>` : '',
    bestiaryZone ? `<a href="${esc(bestiaryZone)}">${T(lang, 'Ouvrir le bestiaire de cette région', 'Open this region’s bestiary')} <span aria-hidden="true">→</span></a>` : ''
  ].filter(Boolean).join('<span aria-hidden="true"> · </span>');
  const npcNote = `<p class="wk-pilot-note">${T(lang, 'Donneurs des quêtes de départ recensées sur cette fiche. Base non officielle. Liens vers cette page, le bestiaire, l’atlas ou la recherche quand la cible existe.', 'Givers of the starting quests listed on this sheet. Unofficial database. Links go to this page, the bestiary, the atlas or search when the target exists.')} ${pill(lang)}</p>`
    + (npcMore ? `<p class="wk-pilot-more">${npcMore}</p>` : '');
  const npcItems = npcs.map(n => {
    const inPageId = n.href?.startsWith('#') ? n.href.slice(1) : (findDirectory(pub.directory, n.name)?.id || '');
    return {
      ...n,
      nameHtml: entityLinkHtml(n.name, destsFor(n.name, {...relOpts, inPageId}), {thirdParty: true, lang})
    };
  });
  const questItems = start.map(q => {
    const inPageId = ids.has(q.id) ? q.id : '';
    return {
      name: q.name,
      nameHtml: entityLinkHtml(q.name, destsFor(q.name, {...relOpts, inPageId}), {thirdParty: true, lang}),
      detail: [T(lang, `Niveau ${q.level}`, `Level ${q.level}`), T(lang, `requis ${q.required}`, `required ${q.required}`), q.faction, q.giver ? T(lang, `donneur : ${q.giver}`, `giver: ${q.giver}`) : ''].filter(Boolean).join(' · '),
      thirdParty: true
    };
  });
  const questNote = `<p class="wk-pilot-note">${T(lang, 'Quêtes de niveau 1–2 et de niveau requis 1, d’après le tableau documenté de la page (index bêta, à confirmer). Noms en anglais. Le « niveau » indiqué ici est le niveau de personnage, pas un palier de métier.', 'Level 1–2 quests with required level 1, from the documented table on this page (beta index, to be confirmed). English names. The level shown here is character level, not a profession skill range.')} ${pill(lang)}</p>`
    + (ids.size ? `<p class="wk-pilot-more"><a href="#quetes-liste">${T(lang, 'Voir toutes les quêtes recensées', 'See every listed quest')} <span aria-hidden="true">→</span></a></p>` : '');

  const objectItems = [];
  const furId = lang === 'en' ? 'r-durotar-tiger-fur' : 'r-fourrure-de-tigre-de-durotar';
  const furName = lang === 'en' ? 'Durotar Tiger Fur' : 'Fourrure de tigre de Durotar';
  if (entry.id === 'forever-zone-durotar' && ids.has(furId)) {
    objectItems.push({
      name: furName,
      nameHtml: entityLinkHtml(furName, destsFor(furName, {...relOpts, inPageId: furId}), {thirdParty: true, lang}),
      detail: T(lang, 'objet de quête (butin)', 'quest item (loot)'),
      thirdParty: true
    });
  }
  const objectNote = objectItems.length
    ? `<p class="wk-pilot-note">${T(lang, 'Objets documentés sur cette fiche. Les gisements (herbes, minerais) ne sont ajoutés que s’ils figurent dans l’atlas.', 'Items documented on this sheet. Gathering nodes (herbs, ore) are added only when they appear in the atlas.')} ${pill(lang)}</p>`
    : '';

  const links = [];
  const seenHref = new Set();
  const addLink = item => {
    if (!item?.href || seenHref.has(item.href)) return;
    seenHref.add(item.href);
    links.push(item);
  };
  for (const item of related) addLink({name: item.title[lang], href: item.href || `${prefix}${entryPath(item, lang)}`, thirdParty: false});
  if (zoneId) addLink({name: T(lang, 'Atlas mondial', 'World Atlas'), href: atlasHref(prefix, lang, zoneId), thirdParty: false});
  if (bestiaryZone) addLink({name: T(lang, 'Bestiaire de cette région', 'This region’s bestiary'), href: bestiaryZone, thirdParty: false});

  const showMap = Boolean(zoneId);

  const missingMap = !showMap
    ? zonePanel('carte-interactive', T(lang, 'Carte', 'Map'), `<p class="wk-map-missing">${T(lang, 'Aucune coordonnée documentée pour cette fiche.', 'No documented coordinates for this sheet.')}</p>`, 'wk-panel-map')
    : '';
  const glance = keyRows(entry, lang, facts, 'glance');
  const rest = keyRows(entry, lang, facts, 'rest');
  return `<div class="wk-pilot-panels" data-pilot="${esc(entry.id)}">`
    + (glance ? zonePanel('donnees-cles', T(lang, 'Données clés', 'Key facts'), glance, 'wk-panel-glance') : '')
    + (showMap ? zonePanel('carte-interactive', T(lang, `Carte de ${name}`, `Map of ${name}`), mapInner, 'wk-panel-map') : missingMap)
    + (rest ? zonePanel('donnees-complement', T(lang, 'Autres données', 'Other facts'), rest) : '')
    + zonePanel('presentation', T(lang, 'Présentation', 'Overview'), presentationInner)
    + (poiItems.length ? zonePanel('points-d-interet', T(lang, 'Points d’intérêt', 'Points of interest'), poiNote + panelList(poiItems, lang)) : '')
    + (npcItems.length ? zonePanel('pnj-importants', T(lang, 'PNJ importants', 'Notable NPCs'), npcNote + panelList(npcItems, lang)) : '')
    + (questItems.length ? zonePanel('quetes-de-depart', T(lang, 'Quêtes de départ', 'Starting quests'), questNote + panelList(questItems, lang)) : '')
    + (objectItems.length ? zonePanel('objets', T(lang, 'Objets', 'Items'), objectNote + panelList(objectItems, lang)) : '')
    + (links.length ? zonePanel('liens-associes', T(lang, 'Liens associés', 'Related links'), panelList(links, lang)) : '')
    + `</div>`;
}

function renderGenericPanels(entry, lang, prefix, related, ctx) {
  const pub = ctx?.published?.[lang] ?? ctx?.published?.fr ?? {leadHtml: ''};
  const lead = pub.leadHtml || (entry.description?.[lang] ? `<p>${esc(entry.description[lang])}</p>` : '');
  const facts = genericFacts(entry, lang, ctx);
  const links = [];
  const seen = new Set();
  for (const item of related) {
    const href = item.href || `${prefix}${entryPath(item, lang)}`;
    if (!href || seen.has(href)) continue;
    seen.add(href);
    links.push({name: item.title[lang], href, thirdParty: false});
  }
  if (!lead && !facts.rows.length && !links.length) return '';
  return `<div class="wk-pilot-panels" data-pilot="${esc(entry.id)}">`
    + (facts.rows.length ? zonePanel('donnees-cles', T(lang, 'Données clés', 'Key facts'), keyRows(entry, lang, facts), 'wk-panel-glance') : '')
    + (lead ? zonePanel('presentation', T(lang, 'Présentation', 'Overview'), `<div class="wk-pilot-lead">${lead}</div>`) : '')
    + (links.length ? zonePanel('liens-associes', T(lang, 'Liens associés', 'Related links'), panelList(links, lang)) : '')
    + `</div>`;
}

export function renderPilotPanels(entry, lang, prefix, related = []) {
  if (!isLayoutEntry(entry)) return '';
  const ctx = ctxOf(entry);
  if (isZoneSheet(entry)) return renderZonePanels(entry, lang, prefix, related, ctx);
  return renderGenericPanels(entry, lang, prefix, related, ctx);
}

/** After the published article is transplanted: drop the duplicated « En bref », move the existing interactive map into the Carte panel. */
export function extractMapWidget(html) {
  if (!html) return '';
  const start = html.search(/<div class="wk-map"/);
  if (start < 0) return '';
  return sliceEl(html, start);
}

export function applyPilotPostprocess(html, {validIds, previous} = {}) {
  if (!html.includes('class="wk-pilot-panels"')) return html;
  const enBref = extractById(html, 'en-bref');
  if (enBref) {
    const lead = enBref.replace(/^<section[^>]*>/, '').replace(/<h2\b[^>]*>[\s\S]*?<\/h2>/, '').replace(/<\/section>\s*$/, '').trim();
    if (lead) html = html.replace(/<div class="wk-pilot-lead">[\s\S]*?<\/div>/, `<div class="wk-pilot-lead">${lead}</div>`);
    html = html.replace(enBref, '');
  }
  const articleStart = html.indexOf('<article class="v2-article"');
  const mapInArticle = articleStart >= 0 ? extractById(html.slice(articleStart), 'carte-interactive') : '';
  let widgetHtml = '';
  let intro = '';
  if (mapInArticle) {
    const mapDivStart = mapInArticle.search(/<div class="wk-map"/);
    if (mapDivStart >= 0) widgetHtml = sliceEl(mapInArticle, mapDivStart);
    intro = mapInArticle.replace(/^<section[^>]*>/, '').replace(/<h2\b[^>]*>[\s\S]*?<\/h2>/, '').replace(widgetHtml, '').replace(/<\/section>\s*$/, '').trim();
  }
  if (!widgetHtml) widgetHtml = extractMapWidget(previous) || extractMapWidget(html);
  if (widgetHtml || intro) {
    const slot = (intro ? `<div class="wk-pilot-map-intro">${intro}</div>` : '') + (widgetHtml || '');
    if (html.includes('<div class="wk-pilot-map-slot"></div>')) {
      html = html.replace('<div class="wk-pilot-map-slot"></div>', `<div class="wk-pilot-map-slot">${slot}</div>`);
    }
    if (mapInArticle) html = html.replace(mapInArticle, '');
  }
  if (validIds?.size) html = rewriteMissingHashes(html, validIds);
  return html;
}

