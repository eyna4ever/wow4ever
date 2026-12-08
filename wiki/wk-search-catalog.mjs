/**
 * Lazy, chunked catalog for the site search (v49 npc+).
 * Loads only the prefix chunk that matches the typed query. Nothing is invented:
 * names, types and zones come from the prebuilt catalog.
 */
import { foldSearch } from './ui-core.mjs?v=45mm3';

const TOKEN = 'fiche01-cache-v1';
const CACHE = 'wk-search-catalog-v' + TOKEN;
const memory = new Map();
let manifest = null;
let manifestPromise = null;

function catalogURL(path, revision = TOKEN) {
  const url = new URL(path, import.meta.url);
  url.searchParams.set('v', revision);
  return url;
}

async function getJSON(url, { revalidate = false } = {}) {
  const href = url.href;
  if (memory.has(href)) return memory.get(href);
  let cache;
  try { cache = await caches.open(CACHE); } catch { /* Cache API optional */ }

  async function fromCache() {
    try {
      const hit = await cache?.match(href);
      if (hit) {
        const data = await hit.json();
        memory.set(href, data);
        return data;
      }
    } catch { /* Ignore unusable cache entries. */ }
    return undefined;
  }

  if (!revalidate) {
    const data = await fromCache();
    if (data !== undefined) return data;
  }
  try {
    const response = await fetch(href, {
      credentials: 'same-origin',
      // Caddy caches assets for a week. Revalidate the manifest on page load
      // before using any locally cached fragments.
      ...(revalidate ? { cache: 'no-cache' } : {}),
    });
    if (!response.ok) throw new Error(String(response.status));
    const data = await response.clone().json();
    memory.set(href, data);
    try { await cache?.put(href, response); } catch { /* Cache API optional */ }
    return data;
  } catch (error) {
    if (revalidate) {
      const data = await fromCache();
      if (data !== undefined) return data;
    }
    throw error;
  }
}

export function chunkKey(folded) {
  // URL-safe: letters and digits only (a "5%" item must not create 5%.json).
  let compact = String(folded || '').replace(/ /g, '').replace(/[^a-z0-9]/g, '_').replace(/_+/g, '_').replace(/^_|_$/g, '');
  if (compact.length >= 2) return compact.slice(0, 2);
  if (compact.length === 1) return compact + '_';
  return '';
}

export async function loadCatalogManifest() {
  if (manifest) return manifest;
  if (!manifestPromise) {
    manifestPromise = getJSON(catalogURL('assets/search/catalog-v49.json'), { revalidate: true }).catch(err => {
      manifestPromise = null;
      throw err;
    });
  }
  manifest = await manifestPromise;
  return manifest;
}

async function loadChunk(key) {
  const man = await loadCatalogManifest();
  const chunk = man.chunks[key];
  if (!chunk) return { e: [] };
  // Only a changed fragment gets a new URL and Cache Storage key.
  const hash = typeof chunk.h === 'string' && /^[a-f0-9]{16,64}$/i.test(chunk.h) ? chunk.h : TOKEN;
  return getJSON(catalogURL(`${man.prefix}${key}.json`, hash));
}

function edit1(a, b) {
  if (a === b) return 0;
  if (Math.abs(a.length - b.length) > 1) return 2;
  if (a.length === b.length) {
    let n = 0;
    for (let i = 0; i < a.length; i += 1) if (a[i] !== b[i] && (n += 1) > 1) return 2;
    return n;
  }
  const [s, l] = a.length < b.length ? [a, b] : [b, a];
  let i = 0, j = 0, n = 0;
  while (i < s.length && j < l.length) {
    if (s[i] === l[j]) { i += 1; j += 1; }
    else { n += 1; j += 1; if (n > 1) return 2; }
  }
  return n + (l.length - j);
}

/* Étape 19 : uniquement le nom et la zone de la langue choisie.
   Si ce nom-là est vide, on reprend l’autre (FR ou EN) déjà présent — rien n’est inventé,
   et aucune autre langue n’est consultée. */
function pickLang(primary, fallback) {
  return (primary && String(primary).trim()) ? primary : (fallback || '');
}
function nameOf(row, lang) {
  return lang === 'en' ? pickLang(row[3], row[2]) : pickLang(row[2], row[3]);
}
function zoneOf(row, lang) {
  return lang === 'en' ? pickLang(row[5], row[4]) : pickLang(row[4], row[5]);
}
function scoreRow(row, terms, lang) {
  const name = foldSearch(nameOf(row, lang));
  const zone = foldSearch(zoneOf(row, lang));
  let score = 0;
  for (const term of terms) {
    if (name === term) score += 80;
    else if (name.startsWith(term)) score += 50;
    else if (name.split(' ').includes(term)) score += 40;
    else if (name.includes(term)) score += 24;
    else if (zone.includes(term)) score += 8;
    else if (term.length >= 4 && (edit1(name, term) === 1 || name.split(' ').some(w => edit1(w, term) === 1))) score += 12;
    else return 0;
  }
  if (name.length) score += Math.max(0, 8 - name.length / 8);
  return score;
}

export async function searchCatalog(query, { lang = 'fr', limit = 12, type = '' } = {}) {
  const phrase = foldSearch(query);
  const terms = phrase.split(' ').filter(Boolean);
  if (terms.length === 0 || phrase.replace(/ /g, '').length < 2) {
    return { total: 0, results: [], terms, types: {}, failed: false };
  }
  let man;
  try { man = await loadCatalogManifest(); }
  catch (e) { return { total: 0, results: [], terms, types: {}, failed: true }; }
  const key = chunkKey(terms[0]);
  let chunk;
  try { chunk = await loadChunk(key); }
  catch (e) { return { total: 0, results: [], terms, types: man.types, failed: true }; }
  const counts = {};
  const scored = [];
  for (const row of chunk.e || []) {
    if (type && row[1] !== type) continue;
    const s = scoreRow(row, terms, lang);
    if (!s) continue;
    counts[row[1]] = (counts[row[1]] || 0) + 1;
    scored.push({ s, row });
  }
  scored.sort((a, b) => b.s - a.s || a.row[3].localeCompare(b.row[3]));
  const results = scored.slice(0, limit).map(({ row }) => shape(row, man, lang));
  return { total: scored.length, results, terms, types: man.types, counts, atlas: man.atlas, failed: false };
}

function localizeSheet(sheet, lang, man) {
  if (!sheet) return '';
  if (lang !== 'en') return sheet;
  const zone = sheet.match(/^fr\/zones\/([^/]+)\/(.*)$/);
  if (zone && man.zones && man.zones[zone[1]] && man.zones[zone[1]].en) {
    return man.zones[zone[1]].en + (zone[2] || '');
  }
  if (sheet.startsWith('fr/guides/atlas-mondial/')) {
    const atlasBase = (man.atlas && man.atlas.en) || 'en/guides/world-atlas/';
    return atlasBase + sheet.slice('fr/guides/atlas-mondial/'.length);
  }
  return sheet
    .replace(/^fr\/objets\//, 'en/items/')
    .replace(/^fr\/creatures\//, 'en/creatures/')
    .replace(/^fr\/metiers\//, 'en/professions/')
    .replace(/^fr\/donjons-raids\//, 'en/dungeons-raids/')
    .replace(/^fr\/quetes\//, 'en/quests/')
    .replace(/^fr\/actualites\//, 'en/news/')
    .replace(/^fr\/guides\//, 'en/guides/')
    .replace(/^fr\/classes\//, 'en/classes/')
    .replace(/^fr\/races\//, 'en/races/')
    .replace(/^fr\/jcj\//, 'en/pvp/')
    .replace(/^fr\/glossaire\//, 'en/glossary/')
    .replace(/^fr\/encyclopedie\//, 'en/encyclopedia/')
    .replace(/^fr\/le-jeu\//, 'en/the-game/')
    .replace(/^fr\/wiki\//, 'en/wiki/')
    .replace(/^fr\//, 'en/');
}

const ATLAS_FOCUS_TYPES = new Set([
  'npc', 'creature', 'object', 'quest', 'poi', 'treasure',
  'pet', 'ore', 'herb', 'service', 'trainer', 'vendor', 'transport'
]);

function atlasBase(man, lang) {
  return lang === 'en'
    ? ((man && man.atlas && man.atlas.en) || 'en/guides/world-atlas/')
    : ((man && man.atlas && man.atlas.fr) || 'fr/guides/atlas-mondial/');
}

function buildAtlasHref(id, zid, name, man, lang) {
  const params = new URLSearchParams();
  if (zid) params.set('z', zid);
  if (id) params.set('m', id);
  if (name) params.set('q', name);
  return `${atlasBase(man, lang)}?${params}`;
}

function sheetHrefOf(sheet, man, lang) {
  if (sheet && !/atlas-mondial|world-atlas/.test(sheet)) return localizeSheet(sheet, lang, man);
  return '';
}

function npcHref(row, man, lang) {
  const [id, typ, fr, en, , , zid, sheet] = row;
  if (zid) {
    const qn = (lang === 'en' ? en : fr) || en || fr;
    return buildAtlasHref(id, zid, qn, man, lang);
  }
  if (sheet && !/atlas-mondial|world-atlas/.test(sheet)) return localizeSheet(sheet, lang, man);
  return '';
}

function shape(row, man, lang) {
  const [id, typ, fr, en, zf, ze, zid, sheet, origin] = row;
  const name = nameOf(row, lang);
  const zone = zoneOf(row, lang);
  const typeLabel = (man.types[typ] && man.types[typ][lang]) || typ;
  const sheetHref = sheetHrefOf(sheet, man, lang);
  const href = (zid && ATLAS_FOCUS_TYPES.has(typ))
    ? buildAtlasHref(id, zid, name, man, lang)
    : (typ === 'npc' ? npcHref(row, man, lang) : localizeSheet(sheet, lang, man));
  return { id, type: typ, typeLabel, name, zone, zid, href, sheetHref, origin, fr, en };
}

export function atlasHref(item, lang = 'fr', man = null) {
  if (!item) return '';
  const name = item.name || (lang === 'en' ? item.en : item.fr) || item.fr || item.en || '';
  if (item.zid || item.id) return buildAtlasHref(item.id, item.zid, name, man, lang);
  return item.href || '';
}
