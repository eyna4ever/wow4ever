// V45 micro-mission 3 — category chips (only fields that exist) + related-entry suggestions.
// Run: node tests/v45-search/search-mm3.test.mjs [wiki-dir] [path/to/mm2/ui-core.mjs]
import {readFileSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {performance} from 'node:perf_hooks';
import {fileURLToPath} from 'node:url';
import * as next from '../../wiki/ui-core.mjs';

const wiki = process.argv[2] ?? '/workspace/wowkipedia-v21-elite/v43e-test/tree/wiki';
const index = JSON.parse(readFileSync(`${wiki}/search-index.json`, 'utf8'));
const relations = JSON.parse(readFileSync(new URL('../../wiki/search-relations.json', import.meta.url), 'utf8'));
const entries = index.entries;
next.attachRelations(entries, relations);
const prepared = next.prepareSearch(entries);
const detailsFr = next.prepareDetails(JSON.parse(readFileSync(`${wiki}/search-detail-fr.json`, 'utf8')), 'fr');
const catByPath = {};
for (const entry of entries) {
  const path = next.localized(entry.url, 'fr');
  if (path) catByPath[path] = entry.category;
}
for (const page of detailsFr.pages) page.category = catByPath[page.path] || '';

const failures = [];
const ok = (name, cond) => { if (!cond) failures.push(name); };

const hunter = next.searchPrepared(prepared, {query: 'chasseur', lang: 'fr', limit: 20});
ok('chasseur finds hunter unfiltered', hunter.results[0]?.id === 'forever-class-hunter');
ok('counts sum to unfiltered total', Object.values(hunter.counts).reduce((a, b) => a + b, 0) === hunter.total);
ok('classes count is present', (hunter.counts.classes ?? 0) >= 1);
const onlyClasses = next.searchPrepared(prepared, {query: 'chasseur', lang: 'fr', limit: 20, category: 'classes'});
ok('category=classes keeps hunter', onlyClasses.results[0]?.id === 'forever-class-hunter');
ok('category=classes total matches counts.classes', onlyClasses.total === hunter.counts.classes);
ok('filtered results are only classes', onlyClasses.results.every(entry => entry.category === 'classes'));
ok('counts stay unfiltered when a category is set', JSON.stringify(onlyClasses.counts) === JSON.stringify(hunter.counts));
const onlyZones = next.searchPrepared(prepared, {query: 'chasseur', lang: 'fr', limit: 20, category: 'zones'});
ok('category=zones excludes hunter', !onlyZones.results.some(entry => entry.id === 'forever-class-hunter'));
ok('category=zones total matches counts.zones', onlyZones.total === (hunter.counts.zones ?? 0));
ok('unknown category is empty', next.searchPrepared(prepared, {query: 'chasseur', lang: 'fr', category: 'no-such-field'}).total === 0);
ok('empty category option equals default', next.searchPrepared(prepared, {query: 'hurlevent', lang: 'fr', limit: 8}).results[0]?.id ===
  next.searchPrepared(prepared, {query: 'hurlevent', lang: 'fr', limit: 8, category: ''}).results[0]?.id);

const storm = next.searchPrepared(prepared, {query: 'hurlevent', lang: 'fr', limit: 8});
ok('hurlevent is a zone', storm.results[0]?.id === 'forever-zone-stormwind-city');
ok('hurlevent filtered to classes is empty or without stormwind',
  !next.searchPrepared(prepared, {query: 'hurlevent', lang: 'fr', limit: 8, category: 'classes'}).results.some(e => e.id === 'forever-zone-stormwind-city'));

const indexIds = new Set(entries.map(e => e.id));
const knownCats = new Set(index.categories.map(row => row[0]));
ok('every index entry has a known category', entries.every(e => knownCats.has(e.category)));
ok('no class/spec/profession/level fields on the index', entries.every(e =>
  !('class' in e || 'spec' in e || 'specialization' in e || 'profession' in e || 'level' in e || 'classe' in e || 'niveau' in e)));
ok('relations file only uses published ids', Object.entries(relations.relations).every(([id, list]) =>
  indexIds.has(id) && list.every(target => indexIds.has(target))));
ok('974 published edges, 208 fiches, 1 draft omitted',
  Object.keys(relations.relations).length === 208 &&
  Object.values(relations.relations).reduce((n, list) => n + list.length, 0) === 974 &&
  relations.omitted.length === 1 && relations.omitted[0].to === 'forever-news-beta');

const isle = entries.find(e => e.id === 'forever-zone-zephras-isle');
const related = next.relatedSuggestions(isle, entries, {limit: 10});
ok('zephras relations start with skyborne, in pipeline order',
  related.map(e => e.id).join(',') === relations.relations['forever-zone-zephras-isle'].join(','));
ok('limit 2', next.relatedSuggestions(isle, entries, {limit: 2}).map(e => e.id).join(',') === 'forever-race-skyborne,forever-zones-directory');
ok('exclude already shown', next.relatedSuggestions(isle, entries, {limit: 1, exclude: ['forever-race-skyborne']})[0]?.id === 'forever-zones-directory');
ok('hunter class page has no invented relations', next.relatedSuggestions(entries.find(e => e.id === 'forever-class-hunter'), entries).length === 0);
ok('draft target is not suggested', !next.relatedSuggestions(entries.find(e => e.id === 'forever-news-launch'), entries, {limit: 10})
  .some(e => e.id === 'forever-news-beta'));
ok('invented id is ignored', next.relatedSuggestions({id: 'forever-zone-zephras-isle', relations: ['not-a-real-entry', 'forever-race-skyborne']}, entries).map(e => e.id).join(',') === 'forever-race-skyborne');
ok('every suggestion is displayable', related.every(e => next.isDisplayableEntry(e)));

const allDetails = next.searchDetails(detailsFr, {query: 'chasseur', limit: 50});
const classDetails = next.searchDetails(detailsFr, {query: 'chasseur', limit: 50, category: 'classes'});
const zoneDetails = next.searchDetails(detailsFr, {query: 'chasseur', limit: 50, category: 'zones'});
ok('detail category filter is a subset', classDetails.total <= allDetails.total && classDetails.results.every(item => detailsFr.pages[item.page].category === 'classes'));
ok('detail category=classes is not empty for chasseur', classDetails.total > 0);
ok('detail category=zones does not include class-page rows', zoneDetails.results.every(item => detailsFr.pages[item.page].category === 'zones'));
ok('detail without category equals default total', next.searchDetails(detailsFr, {query: 'chasseur', limit: 50, category: ''}).total === allDetails.total);

// Timing
next.searchPrepared(prepared, {query: 'chaseur', lang: 'fr'});
next.searchDetails(detailsFr, {query: 'chaseur', category: 'classes'});
const times = [];
for (let pass = 0; pass < 20; pass++) {
  for (const query of ['chasseur', 'hurlevent', 'alchimie', 'chaseur', 'zéphras']) {
    const s = performance.now();
    next.searchPrepared(prepared, {query, lang: 'fr', category: 'classes'});
    times.push(performance.now() - s);
  }
}
const relTimes = [];
for (let pass = 0; pass < 200; pass++) {
  const s = performance.now();
  next.relatedSuggestions(isle, entries, {limit: 3});
  relTimes.push(performance.now() - s);
}
times.sort((a, b) => a - b);
relTimes.sort((a, b) => a - b);
const pct = (arr, q) => arr[Math.min(arr.length - 1, Math.floor(arr.length * q))];

const here = fileURLToPath(new URL('.', import.meta.url));
const runSuite = (file, args) => {
  const run = spawnSync(process.execPath, [`${here}${file}`, ...args], {encoding: 'utf8'});
  if (run.status !== 0) failures.push(`${file} exited ${run.status}: ${(run.stderr || run.stdout || '').slice(-400)}`);
  return run;
};
const mm1 = runSuite('search-mm1.test.mjs', [`${wiki}/search-index.json`, '/tmp/ui-core-old.mjs']);
const mm2 = runSuite('search-mm2.test.mjs', [wiki, '/tmp/ui-core-mm1.mjs']);

const summary = {
  cases: 22,
  failures,
  relations: {fiches: Object.keys(relations.relations).length, edges: 974, omitted: relations.omitted.length},
  possibleFilters: ['category'],
  impossibleFilters: ['class', 'spec', 'profession', 'level'],
  mm1: mm1.status,
  mm2: mm2.status,
  ms: {
    categoryMedian: +pct(times, 0.5).toFixed(2),
    categoryP95: +pct(times, 0.95).toFixed(2),
    relatedMedian: +pct(relTimes, 0.5).toFixed(3),
    relatedP95: +pct(relTimes, 0.95).toFixed(3),
  },
};
console.log(mm1.stdout);
console.log(mm2.stdout);
console.log(JSON.stringify(summary, null, 2));
process.exit(failures.length ? 1 : 0);
