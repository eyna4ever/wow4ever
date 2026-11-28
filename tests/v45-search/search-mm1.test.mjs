// V45 micro-mission 1 — deterministic FR/EN page-search checks: old engine vs new engine on the live v43e search-index.json.
// Run: node tests/v45-search/search-mm1.test.mjs [path/to/search-index.json] [path/to/old/ui-core.mjs]
import {readFileSync} from 'node:fs';
import {performance} from 'node:perf_hooks';
import * as next from '../../wiki/ui-core.mjs';

const indexPath = process.argv[2] ?? '/workspace/wowkipedia-v21-elite/v43e-test/tree/wiki/search-index.json';
const oldPath = process.argv[3] ?? '/tmp/ui-core-old.mjs';
const previous = await import(oldPath);
const entries = JSON.parse(readFileSync(indexPath, 'utf8')).entries;
const nextPrepared = next.prepareSearch(entries), prevPrepared = previous.prepareSearch(entries);

// [lang, query, expected id that must be in the top N, N]
const cases = [
  ['fr', 'chasseur', 'forever-class-hunter', 1], ['en', 'hunter', 'forever-class-hunter', 1],
  ['fr', 'chaseur', 'forever-class-hunter', 3], ['fr', 'chasseu', 'forever-class-hunter', 3], ['en', 'huntr', 'forever-class-hunter', 3],
  ['fr', 'demoniste', 'forever-class-warlock', 1], ['fr', 'démonsite', 'forever-class-warlock', 3], ['en', 'warlok', 'forever-class-warlock', 3],
  ['fr', 'eolides', 'forever-race-skyborne', 3], ['fr', 'eolide', 'forever-race-skyborne', 3], ['en', 'skyborn', 'forever-race-skyborne', 3],
  ['fr', 'shen dralas', 'forever-zone-shendralas', 3], ['fr', 'Shen’dralas', 'forever-zone-shendralas', 1], ['en', 'shendralas', 'forever-zone-shendralas', 3],
  ['fr', "sommet d'hyjal", 'forever-raid-hyjal-summit', 1], ['fr', 'sommet hyjal', 'forever-raid-hyjal-summit', 1], ['en', 'hyjal sumit', 'forever-raid-hyjal-summit', 3],
  ['fr', 'repaire onyxia', 'forever-raid-onyxias-lair', 1], ['en', 'onyxia lair', 'forever-raid-onyxias-lair', 1], ['en', 'onyxias lair', 'forever-raid-onyxias-lair', 1],
  ['fr', 'noiregueules', 'forever-dungeon-blackmaw-hold', 2], ['fr', 'noirgueules', 'forever-dungeon-blackmaw-hold', 3], ['en', 'blackmaw hold', 'forever-dungeon-blackmaw-hold', 2],
  ['fr', 'alchimie', 'forever-professions-recipes-alchemy', 3], ['fr', 'alchmie', 'forever-professions-recipes-alchemy', 3], ['en', 'alchemy', 'forever-professions-recipes-alchemy', 3],
  ['fr', 'ingenierie', 'forever-professions-recipes-engineering', 3], ['en', 'enginering', 'forever-professions-recipes-engineering', 3],
  ['fr', 'enchantement', 'forever-professions-recipes-enchanting', 3], ['en', 'leatherwrking', 'forever-professions-recipes-leatherworking', 3],
  ['fr', 'fossoyeuse', 'forever-zone-undercity', 1], ['fr', 'fosoyeuse', 'forever-zone-undercity', 3], ['en', 'undercty', 'forever-zone-undercity', 3],
  ['fr', 'hurlevent', 'forever-zone-stormwind-city', 1], ['en', 'stormwind', 'forever-zone-stormwind-city', 1], ['en', 'stormwnd', 'forever-zone-stormwind-city', 3],
  ['fr', 'mort vivant', 'forever-race-undead', 3], ['fr', 'elfe nuit', 'forever-race-night-elf', 3], ['en', 'night elf', 'forever-race-night-elf', 1],
  ['fr', 'correctifs', 'forever-news-hotfixes-nov5-6', 3], ['en', 'hotfixes', 'forever-news-hotfixes-nov5-6', 3], ['fr', 'corectifs', 'forever-news-hotfixes-nov5-6', 3],
  ['fr', 'points de rang', 'forever-pvp-rank-points', 1], ['en', 'rank points', 'forever-pvp-rank-points', 1], ['en', 'rank pionts', 'forever-pvp-rank-points', 3],
  ['fr', 'mine morte', 'forever-dungeon-deadmines', 5], ['fr', 'mortemines', 'forever-dungeon-deadmines', 1],
  ['fr', 'stratholm', 'forever-dungeon-stratholme', 1], ['en', 'scholomence', 'forever-dungeon-scholomance', 3],
  ['fr', 'ile de zephras', 'forever-zone-zephras-isle', 1], ['en', 'zephras isle', 'forever-zone-zephras-isle', 1], ['fr', 'zéphras', 'forever-zone-zephras-isle', 3],
];
const rank = (module, prepared, lang, query, id, n) => {
  const found = module.searchPrepared(prepared, {query, lang, limit: Math.max(n, 8)}).results.map(entry => entry.id);
  const at = found.indexOf(id);
  return at >= 0 && at < n ? at + 1 : 0;
};
let passNew = 0, passOld = 0;
const failures = [], regressions = [];
for (const [lang, query, id, n] of cases) {
  const a = rank(next, nextPrepared, lang, query, id, n), b = rank(previous, prevPrepared, lang, query, id, n);
  if (a) passNew++; else failures.push(`${lang} « ${query} » → ${id} (top ${n})`);
  if (b) passOld++;
  if (b && !a) regressions.push(`${lang} « ${query} »`);
}
// Guards: nonsense returns nothing, short terms never turn fuzzy, folding never changes displayed text.
const guards = [
  ['no result for nonsense', next.searchPrepared(nextPrepared, {query: 'zzqxjwv', lang: 'fr'}).total === 0],
  ['no fuzzy under 4 letters', next.searchPrepared(nextPrepared, {query: 'xyz', lang: 'fr'}).total === 0],
  ['exact query is not marked corrected', (next.searchPrepared(nextPrepared, {query: 'chasseur', lang: 'fr'}).corrected ?? []).length === 0],
  ['typo is reported as corrected', JSON.stringify(next.searchPrepared(nextPrepared, {query: 'chaseur', lang: 'fr'}).corrected) === '[["chaseur","chasseur"]]'],
  ['empty query', next.searchPrepared(nextPrepared, {query: '  ', lang: 'fr'}).total === 0],
  ['foldSearch œ/apostrophe', next.foldSearch('Cœur d’Hyjal-Nord') === 'coeur d hyjal nord'],
  ['editDistance transposition = 1', next.editDistance('hunter', 'hutner', 2) === 1],
];
// No lost result: for every title word (FR+EN, ≥3 letters) the new engine returns every page the old engine returned.
let lost = 0, checked = 0;
for (const lang of ['fr', 'en']) {
  const words = new Set(entries.flatMap(entry => (entry.title[lang] ?? '').split(/[^\p{L}\p{N}]+/u).filter(word => word.length >= 3)));
  for (const word of words) {
    const old = new Set(previous.searchPrepared(prevPrepared, {query: word, lang, limit: 500}).results.map(entry => entry.id));
    const now = new Set(next.searchPrepared(nextPrepared, {query: word, lang, limit: 500}).results.map(entry => entry.id));
    checked++; if ([...old].some(id => !now.has(id))) lost++;
  }
}
guards.push([`no lost result on ${checked} title words`, lost === 0]);
const guardFail = guards.filter(([, ok]) => !ok).map(([name]) => name);
// Response time over every case, 20 passes, after one warm-up (includes the one-off vocabulary build in the warm-up).
const t0 = performance.now(); next.prepareSearch(entries); const prepareMs = performance.now() - t0;
const t1 = performance.now(); next.searchPrepared(nextPrepared, {query: 'chaseur', lang: 'fr'}); const warmMs = performance.now() - t1;
const times = [];
for (let pass = 0; pass < 20; pass++) for (const [lang, query] of cases) { const s = performance.now(); next.searchPrepared(nextPrepared, {query, lang}); times.push(performance.now() - s); }
times.sort((x, y) => x - y);
const pct = q => times[Math.min(times.length - 1, Math.floor(times.length * q))].toFixed(2);
const summary = {lostWords: lost, checkedWords: checked, entries: entries.length, cases: cases.length, passNew, passOld, regressions, failures, guardFail,
  ms: {prepare: +prepareMs.toFixed(1), firstTypoQueryWithVocabBuild: +warmMs.toFixed(1), median: +pct(0.5), p95: +pct(0.95), max: +pct(1)}};
console.log(JSON.stringify(summary, null, 2));
process.exit(failures.length || regressions.length || guardFail.length ? 1 : 0);
