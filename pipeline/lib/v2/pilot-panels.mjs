/**
 * V49.1 MM04 — shared centre panels for a zone pilot page (Durotar first).
 * Gated by entry id so MM07 can reuse the same components on other zones.
 * Panels are omitted when the corresponding documented data is missing.
 */
import {ART_LABEL} from '../pages.mjs';
import {entryPath} from '../articles.mjs';
import {entityDestinations, entityLinkHtml, atlasHref, wikiSearchHref, bestiaryHref, rewriteMissingHashes, PILOT_ASSOCIATED} from './relations.mjs';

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

export const PILOT_LAYOUT = new Set(['forever-zone-durotar']);
export const isPilotEntry = entry => PILOT_LAYOUT.has(entry?.id);

export const PILOT_PANORAMA = {
  'forever-zone-durotar': {asset: 'durotar-panorama', widths: [640, 1024, 1280], width: 1280, height: 720}
};

/** @type {Map<string, object>} */
let PILOT_CTX = new Map();
export function setPilotContext(entries) {
  PILOT_CTX = new Map(Object.entries(entries ?? {}));
}
const ctxOf = entry => PILOT_CTX.get(entry?.id) ?? null;

export function pilotFigure(entry, prefix, lang) {
  const img = PILOT_PANORAMA[entry?.id];
  if (!img) return '';
  const base = `${prefix}assets/${img.asset}`;
  const sizes = '(min-width: 1221px) 760px, (min-width: 700px) 92vw, 100vw';
  const srcset = kind => img.widths.map(w => `${base}-${w}.${kind} ${w}w`).join(', ');
  const alt = T(lang, `Illustration d’ambiance de ${entry.title.fr} — ne constitue pas une source`, `Ambiance illustration of ${entry.title.en} — not a source`);
  return `<figure class="v39-figure wk-pilot-pano"><picture><source type="image/avif" srcset="${srcset('avif')}" sizes="${sizes}"><img class="v2-img" src="${base}-1024.webp" srcset="${srcset('webp')}" sizes="${sizes}" width="${img.width}" height="${img.height}" alt="${esc(alt)}" fetchpriority="high" decoding="async"></picture><figcaption>${esc(ART_LABEL[lang])}</figcaption></figure>`;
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
    if (req !== 1 || lvl > 2) return false;
    return none(q.prereq) || /^Cutting Teeth$/i.test(q.name) || /^Cutting Teeth/i.test(q.prereq);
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

function keyRows(entry, lang, facts) {
  const na = T(lang, 'non indiqué', 'not given');
  const rows = [
    {icon: 'continent', label: T(lang, 'Continent', 'Continent'), value: facts.continent, confirmed: true},
    {icon: 'type', label: T(lang, 'Type', 'Type'), value: T(lang, 'Zone', 'Zone'), confirmed: true},
    {icon: 'level', label: T(lang, 'Niveau de zone', 'Zone level'), value: na, confirmed: true, unknown: true},
    {icon: 'flight', label: T(lang, 'Points de vol', 'Flight points'), value: na, confirmed: true, unknown: true},
    {icon: 'faction', label: T(lang, 'Faction', 'Faction'), value: na, confirmed: true, unknown: true}
  ];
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
  return `<ul class="wk-key-rows">${rows.map(row => {
    const val = row.href ? `<a href="${esc(row.href)}">${esc(row.value)}</a>` : esc(row.value);
    const mark = row.draft ? ` ${pill(lang)}` : '';
    return `<li>${ICO[row.icon] ?? ICO.type}<div class="wk-key-body"><p class="wk-key-label">${esc(row.label)}</p><p class="wk-key-value">${val}${mark}</p></div></li>`;
  }).join('')}</ul>`;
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
  for (const id of ['r-innkeeper-grosk', 'r-master-gadrin']) {
    const hit = pub.directory.get(id);
    if (hit) addName(hit.cells?.[0] || textOf(hit.html).split('·')[0], hit.cells ? hit.cells.slice(1, 4).filter(x => x && x !== '—').join(' · ') : hit.text);
  }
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
function destsFor(name, {inPageId, bestiaryIds, atlasNames, prefix, lang, zoneId, sheetHref}) {
  const bestiaryId = bestiaryIds?.has(slugId(name)) ? slugId(name) : (inPageId && bestiaryIds?.has(inPageId) ? inPageId : '');
  return entityDestinations({
    name,
    sheetHref,
    inPageId,
    bestiaryId,
    hasAtlasMarker: atlasNames?.has(String(name).toLowerCase()) || false,
    prefix, lang, zoneId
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

export function renderPilotPanels(entry, lang, prefix, related = []) {
  if (!isPilotEntry(entry)) return '';
  const ctx = ctxOf(entry);
  const pub = ctx?.published?.[lang] ?? ctx?.published?.fr ?? {directory: new Map(), quests: [], leadHtml: ''};
  const chunk = ctx?.chunk ?? null;
  const zoneId = chunk?.zone || 'durotar';
  const continent = T(lang, 'Kalimdor', 'Kalimdor');
  const facts = {
    continent,
    npcShort: 90,
    npcFull: 131,
    questCount: 64,
    questSplit: T(lang, '0 Alliance, 63 Horde, 1 les deux (index bêta)', '0 Alliance, 63 Horde, 1 both (beta index)')
  };
  const start = startQuests(pub.quests ?? []);
  const pois = uniquePois(chunk);
  const npcs = notableNpcs(pub, lang, start);
  const bestiaryIds = ctx?.bestiaryIds?.[lang] ?? ctx?.bestiaryIds?.fr ?? new Set();
  const atlasNames = ctx?.atlasNames ?? atlasNameSet(chunk);
  const ids = pub.ids ?? new Set();
  const relOpts = {bestiaryIds, atlasNames, prefix, lang, zoneId};

  const presentationInner = `<div class="wk-pilot-lead">${pub.leadHtml || `<p>${esc(entry.description?.[lang] ?? '')}</p>`}</div>`;
  const mapInner = `<div class="wk-pilot-map-slot"></div><p class="wk-pilot-map-link"><a class="wk-atlas-link" href="${esc(atlasHref(prefix, lang, zoneId))}">${T(lang, 'Ouvrir dans World Atlas', 'Open in World Atlas')} <span aria-hidden="true">→</span></a></p>`;
  const poiNote = `<p class="wk-pilot-note">${T(lang, 'Objets et trésors recensés sur la carte de zone (noms en anglais : traduction française non indiquée). Positions estimées, base tierce.', 'Objects and treasures listed on the zone map (English names: no French translation given). Estimated positions, third-party data.')} ${pill(lang)}</p>`;
  const poiItems = pois.map(p => {
    const name = p.nameFr || p.nameEn;
    return {
      name,
      nameHtml: entityLinkHtml(name, destsFor(p.nameEn, {...relOpts, inPageId: ''}), {thirdParty: p.thirdParty, lang}),
      detail: [p.nameFr ? p.nameEn : '', p.category === 'chest' ? T(lang, 'coffre', 'chest') : T(lang, 'objet', 'object'), (p.x != null && p.y != null) ? `${p.x}, ${p.y}` : ''].filter(Boolean).join(' · '),
      thirdParty: p.thirdParty
    };
  });
  const bestiaryZone = bestiaryHref(prefix, lang, 'durotar');
  const npcNote = `<p class="wk-pilot-note">${T(lang, 'Personnages présents dans le répertoire de la zone ou comme donneurs des quêtes de départ. Base non officielle. Liens vers cette page, le bestiaire Kalimdor, l’atlas ou la recherche quand la cible existe.', 'Characters listed in the zone directory or as givers of the starting quests. Unofficial database. Links go to this page, the Kalimdor bestiary, the atlas or search when the target exists.')} ${pill(lang)}</p><p class="wk-pilot-more"><a href="#pnj-ou-les-trouver">${T(lang, 'Voir le répertoire complet', 'See the full directory')}</a><span aria-hidden="true"> · </span><a href="${esc(bestiaryZone)}">${T(lang, 'Section Durotar du bestiaire', 'Durotar section of the bestiary')} <span aria-hidden="true">→</span></a></p>`;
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
  const questNote = `<p class="wk-pilot-note">${T(lang, 'Quêtes de niveau 1–2 et de niveau requis 1, d’après le tableau documenté de la page (index bêta, à confirmer). Noms en anglais. Le « niveau » indiqué ici est le niveau de personnage, pas un palier de métier.', 'Level 1–2 quests with required level 1, from the documented table on this page (beta index, to be confirmed). English names. The level shown here is character level, not a profession skill range.')} ${pill(lang)}</p><p class="wk-pilot-more"><a href="#quetes-liste">${T(lang, 'Voir toutes les quêtes recensées', 'See every listed quest')} <span aria-hidden="true">→</span></a></p>`;
  const furId = lang === 'en' ? 'r-durotar-tiger-fur' : 'r-fourrure-de-tigre-de-durotar';
  const furName = lang === 'en' ? 'Durotar Tiger Fur' : 'Fourrure de tigre de Durotar';
  const objectItems = [];
  if (ids.has(furId)) {
    objectItems.push({
      name: furName,
      nameHtml: entityLinkHtml(furName, destsFor(furName, {...relOpts, inPageId: furId}), {thirdParty: true, lang}),
      detail: T(lang, 'objet de quête (butin)', 'quest item (loot)'),
      thirdParty: true
    });
  }
  const matHref = `${prefix}${lang === 'fr' ? 'fr/metiers/materiaux/' : 'en/professions/materials/'}`;
  objectItems.push({
    name: T(lang, 'Matériaux de métier : où les trouver', 'Profession materials: where to find them'),
    href: matHref,
    detail: T(lang, 'Fiche des matériaux ; les vendeurs de Durotar y sont cités (à confirmer). Aucun palier de compétence de métier n’est documenté pour cette zone.', 'Materials sheet; Durotar vendors are listed there (to be confirmed). No profession skill range is documented for this zone.'),
    thirdParty: false
  });
  const objectNote = `<p class="wk-pilot-note">${T(lang, 'Objets documentés sur cette fiche ou comme matériaux vendus dans la zone. Pas de recettes rattachées à Durotar dans le catalogue. Les gisements (herbes, minerais) sont absents de l’atlas.', 'Items documented on this sheet or as materials sold in the zone. No Durotar recipes in the catalog. Gathering nodes (herbs, ore) are absent from the atlas.')} ${pill(lang)}</p>`;
  const links = [];
  const seenHref = new Set();
  const addLink = item => {
    if (!item?.href || seenHref.has(item.href)) return;
    seenHref.add(item.href);
    links.push(item);
  };
  for (const item of related) addLink({name: item.title[lang], href: item.href || `${prefix}${entryPath(item, lang)}`, thirdParty: false});
  addLink({name: T(lang, 'Atlas mondial', 'World Atlas'), href: atlasHref(prefix, lang, zoneId), thirdParty: false});
  addLink({name: T(lang, 'Bestiaire : Kalimdor — Durotar', 'Bestiary: Kalimdor — Durotar'), href: bestiaryZone, thirdParty: false});

  return `<div class="wk-pilot-panels" data-pilot="${esc(entry.id)}">`
    + zonePanel('presentation', T(lang, 'Présentation', 'Overview'), presentationInner)
    + zonePanel('donnees-cles', T(lang, 'Données clés', 'Key facts'), keyRows(entry, lang, facts))
    + zonePanel('carte-interactive', T(lang, 'Carte de Durotar', 'Map of Durotar'), mapInner, 'wk-panel-map')
    + (poiItems.length ? zonePanel('points-d-interet', T(lang, 'Points d’intérêt', 'Points of interest'), poiNote + panelList(poiItems, lang)) : '')
    + (npcItems.length ? zonePanel('pnj-importants', T(lang, 'PNJ importants', 'Notable NPCs'), npcNote + panelList(npcItems, lang)) : '')
    + (questItems.length ? zonePanel('quetes-de-depart', T(lang, 'Quêtes de départ', 'Starting quests'), questNote + panelList(questItems, lang)) : '')
    + (objectItems.length ? zonePanel('objets', T(lang, 'Objets', 'Items'), objectNote + panelList(objectItems, lang)) : '')
    + (links.length ? zonePanel('liens-associes', T(lang, 'Liens associés', 'Related links'), panelList(links, lang)) : '')
    + `</div>`;
}

/** After the published article is transplanted: drop the duplicated « En bref », move the existing interactive map into the Carte panel. */
export function applyPilotPostprocess(html, {validIds} = {}) {
  if (!html.includes('class="wk-pilot-panels"')) return html;
  const enBref = extractById(html, 'en-bref');
  if (enBref) {
    const lead = enBref.replace(/^<section[^>]*>/, '').replace(/<h2\b[^>]*>[\s\S]*?<\/h2>/, '').replace(/<\/section>\s*$/, '').trim();
    if (lead) html = html.replace(/<div class="wk-pilot-lead">[\s\S]*?<\/div>/, `<div class="wk-pilot-lead">${lead}</div>`);
    html = html.replace(enBref, '');
  }
  const mapSec = extractById(html, 'carte-interactive');
  // After render, two nodes may share this id (panel + article). extractById finds the first (the panel).
  const articleStart = html.indexOf('<article class="v2-article"');
  const mapInArticle = articleStart >= 0 ? extractById(html.slice(articleStart), 'carte-interactive') : '';
  if (mapInArticle) {
    const widget = mapInArticle.match(/<div class="wk-map"[\s\S]*$/)?.[0];
    const mapDivStart = mapInArticle.search(/<div class="wk-map"/);
    let widgetHtml = '';
    if (mapDivStart >= 0) widgetHtml = sliceEl(mapInArticle, mapDivStart);
    const intro = mapInArticle.replace(/^<section[^>]*>/, '').replace(/<h2\b[^>]*>[\s\S]*?<\/h2>/, '').replace(widgetHtml, '').replace(/<\/section>\s*$/, '').trim();
    const slot = (intro ? `<div class="wk-pilot-map-intro">${intro}</div>` : '') + (widgetHtml || '');
    html = html.replace('<div class="wk-pilot-map-slot"></div>', `<div class="wk-pilot-map-slot">${slot}</div>`);
    html = html.replace(mapInArticle, '');
  }
  if (validIds?.size) html = rewriteMissingHashes(html, validIds);
  return html;
}
