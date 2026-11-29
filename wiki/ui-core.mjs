/** Browser-safe helpers. Publication validation belongs to documentary.mjs on the server. */
export const SUPPORTED_LANGUAGES = Object.freeze(['fr', 'en']);
export const STORAGE_KEY = 'wow-forever-personal-v1';

export function normalizeQuery(value) {
  return typeof value === 'string'
    ? value.normalize('NFD').replace(/\p{M}/gu, '').toLocaleLowerCase('en').replace(/\s+/gu, ' ').trim()
    : '';
}

export function normalizeLanguage(value) {
  return SUPPORTED_LANGUAGES.includes(value) ? value : 'fr';
}

export function localized(value, lang = 'fr') {
  if (typeof value === 'string') return value;
  if (!value || typeof value !== 'object') return '';
  return typeof value[normalizeLanguage(lang)] === 'string' ? value[normalizeLanguage(lang)] : '';
}

export function entryTitle(entry, lang = 'fr') {
  return localized(entry?.title, lang);
}

/** Defense in depth; source data must already pass the server publication review gate. */
export function isDisplayableEntry(entry) {
  return Boolean(entry && typeof entry === 'object' &&
    typeof entry.id === 'string' && /^[a-z0-9][a-z0-9-]{2,99}$/.test(entry.id) &&
    entry.status === 'published' && entry.publicationValidated === true &&
    ['fr', 'en'].every(lang => entryTitle(entry, lang).trim() && localized(entry.description, lang).trim()) &&
    (!Array.isArray(entry.sources) || (entry.sources.length > 0 &&
    entry.sources.every(source => safeSourceURL(source?.url) && typeof source?.license === 'string' && source.license.trim() && typeof source?.accessedAt === 'string'))));
}

export function safeSourceURL(value) {
  if (typeof value !== 'string') return null;
  try {
    const url = new URL(value);
    return url.protocol === 'https:' && url.hostname && !url.username && !url.password ? url.href : null;
  } catch { return null; }
}

export function searchEntries(entries, {query = '', category = '', favoritesOnly = false, favorites = [], lang = 'fr'} = {}) {
  const terms = normalizeQuery(query).split(' ').filter(Boolean);
  const saved = new Set(Array.isArray(favorites) ? favorites : []);
  const language = normalizeLanguage(lang);
  return (Array.isArray(entries) ? entries : []).filter(entry => {
    if (!isDisplayableEntry(entry) || (category && entry.category !== category) || (favoritesOnly && !saved.has(entry.id))) return false;
    const searchable = normalizeQuery(`${entryTitle(entry, language)} ${localized(entry.description, language)} ${entry.subcategory ?? ''} ${localized(entry.searchText, language)}`);
    return terms.every(term => searchable.includes(term));
  }).sort((first, second) => entryTitle(first, language).localeCompare(entryTitle(second, language), language));
}

/**
 * v17 — search while typing, tuned for phones: the haystacks are normalized ONCE when the index loads
 * (prepareSearch), so each keystroke only runs String.includes over cached strings (searchPrepared).
 * Same matching rule as searchEntries (every term must appear), ranked: title starts with a term >
 * title contains > description > article text only; then alphabetical. Pure function, no DOM.
 */
/**
 * v45 (t436u, micro-mission 1) — same API and same "every term must match" rule, with three additions, zero dependency:
 *  1. folding for search only (œ→oe, æ→ae, ß→ss, apostrophes/hyphens/punctuation → space), so « coeur » finds « cœur »,
 *     « shen dralas » finds « Shen’dralas » and « d hyjal » finds « Sommet d’Hyjal » (display text is never changed);
 *  2. typo tolerance: a term that matches nothing exactly is replaced by the closest words of the index
 *     (Damerau-Levenshtein ≤ 1 up to 7 letters, ≤ 2 from 8; also a one-typo prefix while typing); never under 4 letters;
 *  3. relevance ranking: whole-title > title-prefix > title-word > title-part > description > subcategory/article text,
 *     exact beats corrected, then shorter title, then alphabetical.
 * `corrected` lists [typed, used] pairs so the UI can say « Résultats pour … ». Pure functions, no DOM.
 */
const SEARCH_FOLD = {'œ': 'oe', 'æ': 'ae', 'ß': 'ss', 'ø': 'o', 'ł': 'l', 'đ': 'd'};
export function foldSearch(value) {
  return normalizeQuery(value).replace(/[œæßøłđ]/gu, char => SEARCH_FOLD[char])
    .replace(/[^\p{L}\p{N}+%]+/gu, ' ').replace(/\s+/gu, ' ').trim();
}
export function prepareSearch(entries) {
  return (Array.isArray(entries) ? entries : []).filter(isDisplayableEntry).map(entry => {
    const prepared = {entry};
    for (const lang of SUPPORTED_LANGUAGES) {
      const title = foldSearch(entryTitle(entry, lang)), description = foldSearch(localized(entry.description, lang));
      prepared[lang] = {title, description, words: title.split(' '), compact: title.replaceAll(' ', ''),
        all: `${title} ${description} ${foldSearch(entry.subcategory ?? '')} ${foldSearch(localized(entry.searchText, lang))}`};
    }
    return prepared;
  });
}

/** Optimal-string-alignment distance, abandoned as soon as it exceeds `max` (returns max + 1). */
export function editDistance(a, b, max = 2) {
  const la = a.length, lb = b.length;
  if (Math.abs(la - lb) > max) return max + 1;
  let prev2 = null, prev = Array.from({length: lb + 1}, (_, j) => j);
  for (let i = 1; i <= la; i++) {
    const row = [i];
    let best = i;
    for (let j = 1; j <= lb; j++) {
      const cost = a.charCodeAt(i - 1) === b.charCodeAt(j - 1) ? 0 : 1;
      let value = Math.min(prev[j] + 1, row[j - 1] + 1, prev[j - 1] + cost);
      if (prev2 && i > 1 && j > 1 && a.charCodeAt(i - 1) === b.charCodeAt(j - 2) && a.charCodeAt(i - 2) === b.charCodeAt(j - 1)) value = Math.min(value, prev2[j - 2] + 1);
      row.push(value);
      if (value < best) best = value;
    }
    if (best > max) return max + 1;
    prev2 = prev; prev = row;
  }
  return prev[lb];
}

const vocabularies = new WeakMap();
function vocabulary(prepared, language) {
  let byLanguage = vocabularies.get(prepared);
  if (!byLanguage) { byLanguage = {}; vocabularies.set(prepared, byLanguage); }
  if (byLanguage[language]) return byLanguage[language];
  const counts = new Map();
  for (const item of prepared) {
    const text = item[language], seen = new Set();
    for (const word of text.all.split(' ')) if (word.length >= 3 && !seen.has(word)) { seen.add(word); counts.set(word, (counts.get(word) ?? 0) + 1); }
    for (const word of text.words) if (word.length >= 3 && counts.has(word)) counts.set(word, counts.get(word) + 3);  // title words first
  }
  return byLanguage[language] = [...counts].map(([word, count]) => ({word, count}));
}
/** Closest index words for a term that matches nothing exactly: best first, at most `limit`. */
export function fuzzyTerms(vocab, term, limit = 4) {
  if (term.length < 4 || !Array.isArray(vocab)) return [];
  const max = term.length >= 8 ? 2 : 1, found = [];
  for (const {word, count} of vocab) {
    let distance = Math.abs(word.length - term.length) <= max ? editDistance(term, word, max) : max + 1;
    // typing in progress: one typo in the beginning of a longer word (« chaseu » → « chasseur »)
    // editDistance(..., 1) returns 2 when it gives up; that must not pass the threshold (was a bug for terms ≥ 8).
    if (distance > max && word.length > term.length && word[0] === term[0]) {
      const prefix = editDistance(term, word.slice(0, term.length), 1);
      if (prefix <= 1) distance = prefix + 0.5;
    }
    if (distance <= max || (distance === 0.5 || distance === 1.5)) found.push({word, distance, count});
  }
  return found.sort((a, b) => a.distance - b.distance || b.count - a.count || a.word.localeCompare(b.word)).slice(0, limit).map(item => item.word);
}
export function fuzzyWords(prepared, language, term, limit = 4) {
  return fuzzyTerms(vocabulary(prepared, language), term, limit);
}

/** Build a lookup from a curated {groups:[{terms:[...]}]} file (wiki/search-synonyms.json). */
export function prepareSynonyms(data) {
  const index = new Map();
  if (!data || !Array.isArray(data.groups)) return index;
  for (const group of data.groups) {
    const terms = [...new Set((group.terms ?? []).map(foldSearch).filter(Boolean))];
    if (terms.length < 2) continue;
    for (const term of terms) {
      const keys = [term, ...term.split(' ').filter(word => word.length >= 4)];
      for (const key of keys) {
        const list = index.get(key);
        if (list) { if (!list.includes(terms)) list.push(terms); }
        else index.set(key, [terms]);
      }
    }
  }
  return index;
}
function synonymPhrases(index, key) {
  if (!index || !key) return [];
  const groups = index.get(key) ? [...index.get(key)] : [];
  if (key.length >= 4) {
    for (const [alias, list] of index) {
      if (alias.startsWith(key) && alias !== key) {
        for (const group of list) if (!groups.includes(group)) groups.push(group);
      }
    }
  }
  return [...new Set(groups.flat())].filter(term => term !== key && (term.length >= 4 || key.length <= 3));
}

export function attachRelations(entries, data) {
  const map = data && typeof data === 'object' && data.relations && typeof data.relations === 'object' ? data.relations : data;
  if (!map || typeof map !== 'object' || !Array.isArray(entries)) return entries;
  for (const entry of entries) {
    const list = map[entry.id];
    if (Array.isArray(list) && list.length) entry.relations = list.filter(id => typeof id === 'string');
  }
  return entries;
}

/** Related pages in pipeline order, already published, never invented. */
export function relatedSuggestions(entry, entries, {limit = 3, exclude = []} = {}) {
  const byId = new Map((Array.isArray(entries) ? entries : []).map(item => [item.id, item]));
  const skip = new Set(Array.isArray(exclude) ? exclude : []);
  const out = [];
  for (const id of entry?.relations ?? []) {
    const item = byId.get(id);
    if (!item || item.id === entry.id || skip.has(id) || !isDisplayableEntry(item)) continue;
    out.push(item);
    if (out.length >= Math.max(0, limit)) break;
  }
  return out;
}

export function searchPrepared(prepared, {query = '', lang = 'fr', limit = 8, category = ''} = {}) {
  const phrase = foldSearch(query), terms = phrase.split(' ').filter(Boolean);
  if (!terms.length || !Array.isArray(prepared)) return {total: 0, results: [], counts: {}};
  const language = normalizeLanguage(lang);
  const corrected = [];
  // each term -> itself, plus (when no page title starts with it) its closest index words, ranked below exact hits
  const variants = terms.map(term => {
    const exact = {word: term, fuzzy: false};
    if (term.length < 4 || prepared.some(item => item[language].compact.startsWith(term) || item[language].words.some(word => word.startsWith(term)))) return [exact];
    const close = fuzzyWords(prepared, language, term);
    if (close.length) corrected.push([term, close[0]]);
    return [exact, ...close.map(word => ({word, fuzzy: true}))];
  });
  const tier = (text, word) => text.words.includes(word) ? 12 : text.words.some(w => w.startsWith(word)) ? 9 : text.title.includes(word) || text.compact.includes(word) ? 6
    : text.description.includes(word) ? 3 : text.all.includes(word) ? 1 : -1;
  const scored = [];
  for (const item of prepared) {
    const text = item[language];
    let score = 0, ok = true;
    for (const options of variants) {
      let best = -1;
      for (const {word, fuzzy} of options) {
        const value = tier(text, word);
        if (value >= 0) best = Math.max(best, fuzzy ? Math.max(1, value - 3) : value);
      }
      if (best < 0) { ok = false; break; }
      score += best;
    }
    if (!ok) continue;
    if (text.title === phrase) score += 40;
    else if (text.title.startsWith(phrase)) score += 20;
    else if (text.title.includes(phrase)) score += 10;
    if (terms.every(term => text.title.includes(term))) score += 6;
    scored.push({score, item});
  }
  scored.sort((a, b) => b.score - a.score || a.item[language].title.length - b.item[language].title.length
    || entryTitle(a.item.entry, language).localeCompare(entryTitle(b.item.entry, language), language));
  const counts = {};
  for (const {item} of scored) {
    const id = item.entry.category;
    if (id) counts[id] = (counts[id] ?? 0) + 1;
  }
  const filtered = category ? scored.filter(({item}) => item.entry.category === category) : scored;
  return {total: filtered.length, results: filtered.slice(0, Math.max(0, limit)).map(({item}) => item.entry),
    terms: [...new Set(variants.flat().map(option => option.word))], corrected, counts};
}

export function searchSuggestions(entries, options = {}, limit = 5) {
  if (!normalizeQuery(options.query)) return [];
  const count = Number.isSafeInteger(limit) ? Math.max(0, Math.min(10, limit)) : 5;
  return searchEntries(entries, options).slice(0, count);
}

function cleanStrings(value, maximum = 10_000) {
  return Array.isArray(value) ? [...new Set(value.filter(item => typeof item === 'string' && item.length > 0 && item.length < 200))].slice(0, maximum) : [];
}

export function defaultPersonalState() {
  return {version: 1, lang: 'fr', favorites: [], progress: []};
}

export function readPersonalState(storage) {
  try {
    const value = JSON.parse(storage?.getItem(STORAGE_KEY) ?? 'null');
    if (!value || value.version !== 1 || typeof value !== 'object' || Array.isArray(value)) return defaultPersonalState();
    return {version: 1, lang: normalizeLanguage(value.lang), favorites: cleanStrings(value.favorites), progress: cleanStrings(value.progress)};
  } catch { return defaultPersonalState(); }
}

export function savePersonalState(storage, value) {
  const clean = {version: 1, lang: normalizeLanguage(value?.lang), favorites: cleanStrings(value?.favorites), progress: cleanStrings(value?.progress)};
  try {
    if (!storage || typeof storage.setItem !== 'function') return false;
    storage.setItem(STORAGE_KEY, JSON.stringify(clean));
    return true;
  } catch { return false; }
}

export function toggleValue(values, value) {
  const clean = cleanStrings(values);
  return clean.includes(value) ? clean.filter(item => item !== value) : [...clean, value];
}

export function progressKey(entry, index) {
  if (!entry || !Number.isSafeInteger(entry.version) || !Number.isSafeInteger(index) || index < 0) return null;
  return `${entry.id}:v${entry.version}:step:${index}`;
}

export function guideProgress(entry, completed = []) {
  const steps = Array.isArray(entry?.steps) ? entry.steps : [];
  const saved = new Set(Array.isArray(completed) ? completed : []);
  const done = steps.reduce((count, _, index) => count + (saved.has(progressKey(entry, index)) ? 1 : 0), 0);
  return {done, total: steps.length, percent: steps.length ? Math.round(done * 100 / steps.length) : 0};
}

export function relatedEntries(entry, entries) {
  const links = new Set(Array.isArray(entry?.relations) ? entry.relations : []);
  return (Array.isArray(entries) ? entries : []).filter(item => isDisplayableEntry(item) && links.has(item.id) && item.id !== entry?.id);
}

/** Relative-to-root page path of an entry for a language, or null when unsafe. */
export function entryPagePath(entry, lang = 'fr') {
  const path = localized(entry?.url, lang);
  return /^(fr|en)\/[a-z0-9-]+\/[a-z0-9-]+\/$/.test(path) ? path : null;
}

/**
 * v42b (t409u/t410u) — detailed search: NPCs, creatures, bosses, quests, quest and vendor items, materials, recipes,
 * mounts, pets, toys, legacy rewards, classes, places and page sections, each pointing to its exact anchor.
 * The per-language index (search-detail-fr.json / -en.json) is compact: [name, type, page, anchor, detail];
 * an empty anchor means detailAnchor(name); a numeric detail points into the shared detail table.
 */
export function detailAnchor(name) {
  const base = String(name ?? '').normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40);
  return `r-${base || 'x'}`;
}
export function prepareDetails(data, lang = 'fr', synonyms = null) {
  if (!data || !Array.isArray(data.r) || !Array.isArray(data.pages) || !Array.isArray(data.types)) return null;
  const language = normalizeLanguage(lang), col = language === 'en' ? 2 : 1;
  const types = data.types.map(type => ({key: String(type[0]), label: String(type[col] ?? '')}));
  const pages = data.pages.map(page => ({path: String(page[0] ?? ''), title: String(page[1] ?? '')}));
  const table = Array.isArray(data.d) ? data.d : [];
  const items = [];
  // t411u: hidden French keywords for creatures whose names exist only in English (FR index only; page text unchanged).
  const syn = Array.isArray(data.syn) ? data.syn.filter(pair => Array.isArray(pair) && typeof pair[0] === 'string' && typeof pair[1] === 'string')
    .map(([word, keywords]) => [foldSearch(word), foldSearch(keywords)]) : [];
  for (const row of data.r) {
    if (!Array.isArray(row) || typeof row[0] !== 'string' || !types[row[1]] || !pages[row[2]]) continue;
    const detail = typeof row[4] === 'number' ? String(table[row[4]] ?? '') : String(row[4] ?? '');
    const name = row[0], type = types[row[1]], page = pages[row[2]];
    const anchor = row[3] ? String(row[3]) : detailAnchor(name);
    const text = typeof row[5] === 'string' ? row[5] : '';
    if (!/^(fr|en)\/[a-z0-9-]+\/[a-z0-9-]+\/$/.test(page.path) || !/^[a-z0-9-]{1,80}$/.test(anchor)) continue;
    const folded = foldSearch(name), words = folded.split(' ').filter(Boolean);
    const hidden = syn.length && (type.key === 'creature' || type.key === 'boss')
      ? syn.filter(([word]) => word.includes(' ') ? folded.includes(word) : words.some(w => w === word || w === `${word}s`)).map(([, keywords]) => foldSearch(keywords)).filter(Boolean).join(' ') : '';
    const rest = foldSearch(`${detail} ${text} ${type.label} ${type.key.replace('_', ' ')}`), where = foldSearch(page.title);
    const hay = `${folded} ${hidden} ${rest} ${where}`;
    items.push({name, type: row[1], detail, text, page: row[2], anchor, folded, words, syn: hidden, rest, where, hay,
      hayWords: hay.split(' ').filter(Boolean)});
  }
  return {types, pages, items, synonyms: prepareSynonyms(synonyms)};
}

const detailVocabularies = new WeakMap();
function detailIndex(prepared) {
  const cached = detailVocabularies.get(prepared);
  if (cached) return cached;
  const counts = new Map(), known = new Set();
  for (const item of prepared.items) {
    const seen = new Set();
    for (const word of [...item.words, ...(item.syn ? item.syn.split(' ') : []), ...item.where.split(' ')]) {
      if (word.length >= 3 && !seen.has(word)) { seen.add(word); counts.set(word, (counts.get(word) ?? 0) + 1); }
      if (word) known.add(word);
    }
    for (const word of item.words) if (word.length >= 3 && counts.has(word)) counts.set(word, counts.get(word) + 3);
  }
  if (prepared.synonyms) {
    for (const key of prepared.synonyms.keys()) {
      for (const word of key.split(' ')) {
        if (word.length >= 3) { counts.set(word, (counts.get(word) ?? 0) + 2); known.add(word); }
      }
    }
  }
  const index = {vocab: [...counts].map(([word, count]) => ({word, count})), known};
  detailVocabularies.set(prepared, index);
  return index;
}
function detailVocabulary(prepared) { return detailIndex(prepared).vocab; }
function detailKnown(prepared, term) { return detailIndex(prepared).known.has(term); }

/** Score one variant (a word or a synonym phrase) against a detailed entry. Short tokens (≤3) must match a whole word. */
function scoreDetailVariant(item, word) {
  const parts = word.split(' ').filter(Boolean);
  const hay = item.hay, hayWords = item.hayWords;
  const whole = token => hayWords.includes(token);
  const starts = token => item.words.some(w => w.startsWith(token)) || (item.syn ? item.syn.split(' ').some(w => w.startsWith(token)) : false);
  if (parts.length > 1) {
    // Synonym phrases only score on the name and the page title, never on the article body
    // (long titles would otherwise match every creature whose text merely mentions the place).
    if (item.folded.includes(word) || item.where.includes(word)) return 5;
    if (parts.every(part => starts(part) || item.folded.includes(part) || item.where.split(' ').includes(part))) return 4;
    return -1;
  }
  if (word.length <= 3) {
    if (item.syn && item.syn.split(' ').some(w => w === word)) return 5;
    if (item.words.includes(word)) return 4;
    if (whole(word) && item.rest.split(' ').includes(word)) return 1;
    if (whole(word) && item.where.split(' ').includes(word)) return 0;
    return -1;
  }
  if (item.words.includes(word) || item.words.some(w => w.startsWith(word))) return 6;
  if (item.syn && item.syn.split(' ').some(w => w.startsWith(word))) return 5;  // t411u: « sanglier » lists the boars first
  if (item.folded.includes(word)) return 2;
  if (item.rest.includes(word)) return 1;
  if (item.where.includes(word)) return 0;
  return -1;
}

export function searchDetails(prepared, {query = '', type = -1, limit = 20, category = ''} = {}) {
  const phrase = foldSearch(query), terms = phrase.split(' ').filter(Boolean);
  const empty = {total: 0, counts: {}, results: [], terms, corrected: []};
  if (!terms.length || !prepared) return empty;
  const synIndex = prepared.synonyms;
  const corrected = [];
  const variants = terms.map(term => {
    const options = [{word: term, fuzzy: false, syn: false}];
    for (const extra of synonymPhrases(synIndex, term)) options.push({word: extra, fuzzy: false, syn: true});
    // multi-word query: "blackfathom deeps" as a whole alias
    const known = options.length > 1 || detailKnown(prepared, term);
    if (term.length >= 4 && !known) {
      const close = fuzzyTerms(detailVocabulary(prepared), term);
      if (close.length) {
        corrected.push([term, close[0]]);
        for (const word of close) {
          options.push({word, fuzzy: true, syn: false});
          for (const extra of synonymPhrases(synIndex, word)) options.push({word: extra, fuzzy: true, syn: true});
        }
      }
    }
    return options;
  });
  // whole-phrase synonym (e.g. « blackfathom deeps » or « ile de zephras »)
  const phraseExtras = synonymPhrases(synIndex, phrase);
  const scored = [], counts = {};
  for (const item of prepared.items) {
    let score = 0, ok = true;
    if (phraseExtras.length && (scoreDetailVariant(item, phrase) >= 0 || phraseExtras.some(extra => scoreDetailVariant(item, extra) >= 0))) {
      score += 6;
    }
    for (const options of variants) {
      let best = -1;
      for (const option of options) {
        const value = scoreDetailVariant(item, option.word);
        if (value >= 0) best = Math.max(best, option.fuzzy ? Math.max(0, value - 3) : option.syn && value >= 4 ? value + 1 : value);
      }
      if (best < 0) { ok = false; break; }
      score += best;
    }
    if (!ok || (score === 0 && terms.length === 1 && !phraseExtras.length)) continue;
    if (category && prepared.pages[item.page]?.category !== category) continue;
    counts[item.type] = (counts[item.type] ?? 0) + 1;
    if (type >= 0 && item.type !== type) continue;
    scored.push({score, item});
  }
  scored.sort((a, b) => b.score - a.score || a.item.name.length - b.item.name.length || a.item.type - b.item.type || a.item.name.localeCompare(b.item.name));
  const total = Object.values(counts).reduce((sum, n) => sum + n, 0);
  return {total, shown: scored.length, counts, results: scored.slice(0, Math.max(0, limit)).map(({item}) => item), terms: [...new Set(variants.flat().map(option => option.word))], corrected};
}


// v42b: short excerpt of an article passage around the first matching term (same length per character, so positions match).
export function detailSnippet(item, terms = [], size = 90) {
  if (!item || !item.text) return item?.detail ?? '';
  const chars = [...item.text], folded = chars.map(c => c.normalize('NFD').replace(/\p{M}/gu, '').toLocaleLowerCase('en').slice(0, 1) || ' ').join('');
  const hits = terms.map(term => folded.indexOf(term)).filter(i => i >= 0), at = hits.length ? Math.min(...hits) : 0;
  const from = Math.max(0, at - 25), part = chars.slice(from, from + size).join('').trim();
  return (from > 0 ? '… ' : '') + part + (from + size < chars.length ? ' …' : '');
}
