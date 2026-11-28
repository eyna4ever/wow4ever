// V45 micro-mission 2 — detailed search: curated FR/EN synonyms + typo tolerance.
// Run: node tests/v45-search/search-mm2.test.mjs [wiki-dir] [path/to/mm1/ui-core.mjs]
import {readFileSync} from 'node:fs';
import {performance} from 'node:perf_hooks';
import {pathToFileURL} from 'node:url';
import * as next from '../../wiki/ui-core.mjs';

const wiki = process.argv[2] ?? '/workspace/wowkipedia-v21-elite/v43e-test/tree/wiki';
const oldPath = process.argv[3] ?? '/tmp/ui-core-mm1.mjs';
const previous = await import(pathToFileURL(oldPath).href);
const synonyms = JSON.parse(readFileSync(new URL('../../wiki/search-synonyms.json', import.meta.url), 'utf8'));
const details = {
  fr: JSON.parse(readFileSync(`${wiki}/search-detail-fr.json`, 'utf8')),
  en: JSON.parse(readFileSync(`${wiki}/search-detail-en.json`, 'utf8')),
};
const nextPrep = {
  fr: next.prepareDetails(details.fr, 'fr', synonyms),
  en: next.prepareDetails(details.en, 'en', synonyms),
};
const prevPrep = {
  fr: previous.prepareDetails(details.fr, 'fr'),
  en: previous.prepareDetails(details.en, 'en'),
};

const keyOf = item => `${item.page}#${item.anchor}#${item.name}`;
const names = (found) => found.results.map(item => item.name);
const hay = (found, prepared) => found.results.map(item => `${item.name} ${prepared.pages[item.page]?.title ?? ''} ${item.detail ?? ''}`).join(' | ').toLowerCase();

// [lang, query, needle that must appear in the top N names/titles, N]
const cases = [
  // existing t411u French creature keywords (must not regress)
  ['fr', 'sanglier', 'boar', 8],
  ['fr', 'loup', 'wolf', 8],
  ['fr', 'araignée', 'spider', 8],
  ['fr', 'chauve-souris', 'bat', 8],
  // FR↔EN page-title aliases from the index
  ['fr', 'hunter', 'chasseur', 8],
  ['en', 'chasseur', 'hunter', 8],
  ['fr', 'warlock', 'démoniste', 8],
  ['en', 'démoniste', 'warlock', 8],
  ['fr', 'skyborne', 'éolide', 8],
  ['en', 'éolides', 'skyborne', 8],
  ['fr', 'stormwind', 'hurlevent', 8],
  ['en', 'hurlevent', 'stormwind', 8],
  ['fr', 'blackfathom', 'brassenoire', 8],
  ['en', 'brassenoire', 'blackfathom', 8],
  ['fr', 'alchemy', 'alchimie', 8],
  ['en', 'alchimie', 'alchemy', 8],
  ['fr', 'leatherworking', 'cuir', 8],
  ['en', 'fossoyeuse', 'undercity', 8],
  ['fr', 'ironforge', 'forgefer', 8],
  // curated abbreviations
  ['fr', 'hv', 'hurlevent', 8],
  ['en', 'hv', 'stormwind', 8],
  ['fr', 'bfd', 'brassenoire', 8],
  ['en', 'bfd', 'blackfathom', 8],
  ['fr', 'av', 'alterac', 8],
  ['en', 'av', 'alterac', 8],
  ['fr', 'npc', 'pnj', 8],
  ['en', 'pnj', 'npc', 8],
  ['fr', 'wc', 'lamentation', 8],
  ['en', 'sm', 'scarlet', 8],
  ['fr', 'rfc', 'ragefeu', 8],
  ['en', 'if', 'ironforge', 8],
  ['fr', 'jcj', 'pvp', 12],
  // typo tolerance in detailed names
  ['fr', 'chaseur', 'chasseur', 8],
  ['en', 'huntr', 'hunter', 8],
  ['fr', 'hurlevnt', 'hurlevent', 8],
  ['en', 'stormwnd', 'stormwind', 8],
  ['fr', 'brassenoir', 'brassenoire', 8],
  ['en', 'blackfathom deeps', 'blackfathom', 8],
  ['fr', 'stratholm', 'stratholme', 8],
  ['en', 'scholomence', 'scholomance', 8],
  ['fr', 'zéphras', 'zéphras', 8],
  ['en', 'zephras', 'zephras', 8],
  ['fr', 'alchmie', 'alchimie', 8],
  ['en', 'enginering', 'engineering', 8],
  // typo + synonym
  ['fr', 'stormwnd', 'hurlevent', 8],
  ['en', 'chaseur', 'hunter', 8],
];

let passNew = 0, passOld = 0;
const failures = [], regressions = [];
for (const [lang, query, needle, n] of cases) {
  const now = next.searchDetails(nextPrep[lang], {query, limit: n});
  const old = previous.searchDetails(prevPrep[lang], {query, limit: n});
  const okNew = hay(now, nextPrep[lang]).includes(needle.toLowerCase()) && now.total > 0;
  const okOld = hay(old, prevPrep[lang]).includes(needle.toLowerCase()) && old.total > 0;
  if (okNew) passNew++; else failures.push(`${lang} « ${query} » → ${needle} (top ${n}, got: ${names(now).slice(0, 5).join(' / ') || '∅'})`);
  if (okOld) passOld++;
  if (okOld && !okNew) regressions.push(`${lang} « ${query} »`);
}

// Guards
const guards = [
  ['no result for nonsense', next.searchDetails(nextPrep.fr, {query: 'zzqxjwv'}).total === 0],
  ['no fuzzy under 4 letters', next.searchDetails(nextPrep.fr, {query: 'xyz'}).total === 0],
  ['exact not corrected', (next.searchDetails(nextPrep.fr, {query: 'chasseur'}).corrected ?? []).length === 0],
  ['typo is reported as corrected', (next.searchDetails(nextPrep.fr, {query: 'chaseur'}).corrected ?? []).some(pair => pair[0] === 'chaseur')],
  ['empty query', next.searchDetails(nextPrep.fr, {query: '  '}).total === 0],
  ['synonym groups loaded', nextPrep.fr.synonyms.size > 0 && nextPrep.en.synonyms.size > 0],
];

// 0 regression: exact name prefixes (≥4 letters) — every old hit stays in the new result set (limit 200).
let lost = 0, checked = 0;
const samples = {fr: [], en: []};
for (const lang of ['fr', 'en']) {
  const seen = new Set();
  for (const item of prevPrep[lang].items) {
    const word = item.words[0];
    if (!word || word.length < 4 || seen.has(word)) continue;
    seen.add(word);
    samples[lang].push(word);
    if (samples[lang].length >= 80) break;
  }
}
for (const lang of ['fr', 'en']) {
  for (const word of samples[lang]) {
    const old = previous.searchDetails(prevPrep[lang], {query: word, limit: 20});
    const now = next.searchDetails(nextPrep[lang], {query: word, limit: 10000});
    const nowKeys = new Set(now.results.map(keyOf));
    checked++;
    if (old.results.some(item => !nowKeys.has(keyOf(item)))) lost++;
  }
}
guards.push([`no lost result on ${checked} exact detail words (lost=${lost})`, lost === 0]);
const guardFail = guards.filter(([, ok]) => !ok).map(([name]) => name);

// Timing: prepare + typo/synonym queries, after a warm-up
const t0 = performance.now();
next.prepareDetails(details.fr, 'fr', synonyms);
const prepareMs = performance.now() - t0;
next.searchDetails(nextPrep.fr, {query: 'chaseur'});
const times = [];
for (let pass = 0; pass < 2; pass++) {
  for (const [lang, query] of cases) {
    const start = performance.now();
    next.searchDetails(nextPrep[lang], {query, limit: 20});
    times.push(performance.now() - start);
  }
}
times.sort((a, b) => a - b);
const pct = q => times[Math.min(times.length - 1, Math.floor(times.length * q))];
const summary = {
  items: {fr: nextPrep.fr.items.length, en: nextPrep.en.items.length, groups: synonyms.groups.length},
  cases: cases.length, passNew, passOld, regressions, failures, guardFail,
  lost, checked,
  ms: {prepare: +prepareMs.toFixed(1), median: +pct(0.5).toFixed(1), p95: +pct(0.95).toFixed(1), max: +pct(1).toFixed(1)},
};
console.log(JSON.stringify(summary, null, 2));
process.exit(failures.length || regressions.length || guardFail.length ? 1 : 0);
