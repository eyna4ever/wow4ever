// V46 MM2 — calculateur de composants + filtres de recettes (fonctions pures de wiki/craft-core.mjs et contrôles statiques de l'interface).
// Lancer (depuis la racine du dépôt) : node --test tests/v46-crafting/craft-mm2.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import * as core from '../../wiki/craft-core.mjs';

const root = new URL('../../', import.meta.url);
const read = path => readFileSync(new URL(path, root), 'utf8');
const data = JSON.parse(read('wiki/crafting-data.json'));
const full = JSON.parse(read('pipeline/data/professions/professions-v46.json'));
const P = core.prepareCraft(data);

// Jeu minimal à valeurs connues pour l'arithmétique exacte.
const mini = core.prepareCraft({
  kinds: ['unknown', 'trainer'], professions: [{id: 'alchemy', f: 'A', e: 'A', u: {fr: '', en: ''}}], matPages: [], materials: {'1': {f: 'Lin', e: 'Linen', p: 0}, '2': {f: 'Fil', e: 'Thread', p: 0}, '3': {f: 'Cuir', e: 'Leather', p: 0}, '4': {f: null, e: null, p: 0}},
  recipes: [
    {i: 'a', p: 0, f: 'Alpha', e: 'Alpha', s: 10, k: 0, af: '', ae: '', r: [[[1, 2]], [[2, 1]]]},
    {i: 'b', p: 0, f: 'Bêta', e: 'Beta', s: 20, k: 1, af: '', ae: '', r: [[[1, 1]], [[3, 4], [4, 6]]]},
    {i: 'c', p: 0, f: 'Gamma', e: 'Gamma', s: null, k: 0, af: '', ae: '', r: null}]});
const totals = res => Object.fromEntries(res.totals.map(t => [t.itemId, t.qty]));

test('calcul exact : quantités, cumul entre recettes, composants partagés', () => {
  assert.deepEqual(totals(core.computeBasket(mini, [{id: 'a', qty: 3}])), {1: 6, 2: 3});
  assert.deepEqual(totals(core.computeBasket(mini, [{id: 'a', qty: 3}, {id: 'b', qty: 2, choices: {1: 0}}])), {1: 8, 2: 3, 3: 8});
});

test('alternatives « A ou B » : jamais devinées, jamais comptées sans choix', () => {
  const none = core.computeBasket(mini, [{id: 'b', qty: 2}]);
  assert.deepEqual(totals(none), {1: 2});
  assert.deepEqual(none.pending, [{id: 'b', slot: 1, options: [{itemId: 3, qty: 8}, {itemId: 4, qty: 12}]}]);
  assert.deepEqual(totals(core.computeBasket(mini, [{id: 'b', qty: 2, choices: {1: 1}}])), {1: 2, 4: 12});
  const bad = core.computeBasket(mini, [{id: 'b', qty: 1, choices: {1: 7, 0: 0, 9: 1, x: 'y'}}]);   // choix hors bornes, sur un composant obligatoire, ou absurde : ignorés
  assert.equal(bad.pending.length, 1); assert.deepEqual(totals(bad), {1: 1});
});

test('recette sans composants publiés : signalée, jamais comptée ; entrées invalides écartées', () => {
  const res = core.computeBasket(mini, [{id: 'c', qty: 4}, {id: 'zzz', qty: 1}, {id: 'a', qty: 1}, {id: 'a', qty: 9}, null, 'x']);
  assert.deepEqual(res.unknown, ['c']); assert.deepEqual(totals(res), {1: 2, 2: 1});
  assert.deepEqual(core.sanitizeBasket(mini, [{id: 'a', qty: 1}, {id: 'a', qty: 9}]).map(e => e.qty), [1]);
});

test('quantité bornée à 1–999, entiers uniquement', () => {
  assert.deepEqual([0, -5, 'abc', NaN, 5000, 2.9, '7', null, undefined].map(core.clampQty), [1, 1, 1, 1, 999, 2, 7, 1, 1]);
});

test('noms de matériaux : illisible = libellé des fiches du wiki', () => {
  assert.equal(core.materialName(mini.data, 4, 'fr'), 'objet n° 4 (nom non lisible)');
  assert.equal(core.materialName(mini.data, 4, 'en'), 'item #4 (name unreadable)');
  assert.equal(core.materialName(mini.data, 1, 'en'), 'Linen');
  assert.equal(core.sortTotals(mini.data, [{itemId: 2, qty: 1}, {itemId: 1, qty: 1}], 'fr')[0].itemId, 2);   // « Fil » avant « Lin »
});

test('liste copiable : certains, à choisir, non indiqués', () => {
  const text = core.basketText(mini, [{id: 'b', qty: 2}, {id: 'c', qty: 1}], 'fr');
  assert.match(text, /^2× Bêta\n1× Gamma\n\n2× Lin\nÀ choisir \(Bêta\) : 8× Cuir ou 12× objet n° 4 \(nom non lisible\)\nGamma : composants non indiqués$/);
  assert.match(core.basketText(mini, [{id: 'b', qty: 1}], 'en'), /To choose \(Beta\) : 4× Leather or 6× item #4/);
});

test('données réelles : crafting-data.json = professions-v46.json (rien ajouté, rien perdu)', () => {
  assert.equal(data.recipes.length, 2153); assert.equal(full.recipes.length, 2153);
  assert.deepEqual(data.recipes.map(r => r.i), full.recipes.map(r => r.id));
  let alts = 0, nulls = 0;
  full.recipes.forEach((fr, n) => {
    const r = data.recipes[n];
    assert.equal(data.kinds[r.k], fr.acquisition.kind); assert.equal(r.s, fr.skill); assert.equal(data.professions[r.p].id, fr.profession);
    if (fr.reagents == null) { nulls++; assert.equal(r.r, null); return; }
    assert.deepEqual(r.r, fr.reagents.map(c => [[c.itemId, c.qty], ...(c.or ?? []).map(x => [x.itemId, x.qty])]));
    alts += r.r.reduce((sum, slot) => sum + slot.length - 1, 0);
    for (const slot of r.r) for (const [id] of slot) assert.ok(data.materials[String(id)], `matériau ${id}`);
  });
  assert.equal(alts, 34); assert.equal(nulls, 5);
  assert.equal(Object.keys(data.materials).length, full.materials.length);
  assert.equal(Object.values(data.materials).filter(m => !m.f || !m.e).length, 22);
  const run = spawnSync('python3', [new URL('outils/v46/build_craft_runtime.py', root).pathname, '--check'], {encoding: 'utf8'});
  assert.equal(run.status, 0, run.stdout + run.stderr);
});

test('toutes les recettes : le total = composants obligatoires + options choisies ; sans choix les alternatives restent « à choisir »', () => {
  for (const r of data.recipes) {
    if (r.r == null) continue;
    const want = {}, wantFirst = {};
    for (const slot of r.r) { if (slot.length === 1) want[slot[0][0]] = (want[slot[0][0]] ?? 0) + slot[0][1] * 2; wantFirst[slot[0][0]] = (wantFirst[slot[0][0]] ?? 0) + slot[0][1] * 2; }
    const alt = r.r.filter(slot => slot.length > 1);
    const none = core.computeBasket(P, [{id: r.i, qty: 2}]);
    assert.deepEqual(totals(none), want, r.i); assert.equal(none.pending.length, alt.length, r.i);
    const choices = Object.fromEntries(r.r.map((slot, n) => [n, 0]));
    assert.deepEqual(totals(core.computeBasket(P, [{id: r.i, qty: 2, choices}])), wantFirst, r.i);
  }
});

test('filtres : métier, compétence (bornes incluses), origine, comptes identiques au jeu de données', () => {
  for (const cov of full.coverage.perProfession) assert.equal(core.filterRecipes(P, {profession: cov.profession}).length, cov.recipes, cov.profession);
  assert.equal(core.filterRecipes(P, {}).length, 2153);
  const kinds = full.coverage.total.acquisition;
  for (const [k, n] of Object.entries(kinds)) assert.equal(core.filterRecipes(P, {kinds: [k]}).length, n, k);
  assert.equal(core.filterRecipes(P, {kinds: ['trainer', 'reputation']}).length, kinds.trainer + kinds.reputation);
  const range = core.filterRecipes(P, {profession: 'alchemy', skillMin: 1, skillMax: 75});
  assert.ok(range.length > 0 && range.every(r => r.s >= 1 && r.s <= 75));
  assert.equal(range.length, full.recipes.filter(r => r.profession === 'alchemy' && r.skill >= 1 && r.skill <= 75).length);
  const edge = full.recipes.find(r => r.profession === 'alchemy' && r.skill === 75) ?? full.recipes.find(r => r.profession === 'alchemy' && r.skill > 75);
  assert.ok(core.filterRecipes(P, {profession: 'alchemy', skillMin: edge.skill, skillMax: edge.skill}).some(r => r.i === edge.id));
  assert.deepEqual(core.filterRecipes(P, {skillMin: 200}).map(r => r.s).every(s => s >= 200), true);
  // compétence non publiée : exclue dès qu'une borne est posée, présente sinon
  const nullSkill = full.recipes.filter(r => r.skill == null).length; assert.ok(nullSkill > 0);
  assert.equal(core.filterRecipes(P, {}).filter(r => r.s == null).length, nullSkill);
  assert.equal(core.filterRecipes(P, {skillMin: 1}).filter(r => r.s == null).length, 0);
  assert.equal(core.filterRecipes(P, {skillMax: 375}).length, 2153 - nullSkill);
});

test('recherche : FR et EN, accents, ET entre les mots, tolérance aux fautes (moteur V45), tri par compétence', () => {
  const ids = query => core.filterRecipes(P, {query, profession: 'alchemy'}).map(r => r.i);
  assert.ok(ids('elixir de force').length > 0);
  assert.deepEqual(ids('élixir de force'), ids('ELIXIR   de   force'));
  assert.deepEqual(ids('elexir de force'), ids('elixir de force'));          // faute de frappe corrigée comme dans la recherche
  assert.ok(ids('minor strength').includes('rcp:alchemy:elixir-of-minor-strength'));   // un nom anglais trouve la recette sur une page française
  assert.ok(ids('force mineure').includes('rcp:alchemy:elixir-of-minor-strength'));
  assert.ok(ids('force mineure').length > ids('force mineure arcanes').length);
  assert.deepEqual(ids('zzzqx'), []);
  const sorted = core.filterRecipes(P, {profession: 'alchemy', lang: 'en'}).map(r => r.s);
  assert.deepEqual(sorted, [...sorted].sort((a, b) => a - b));
  assert.deepEqual(core.filterRecipes(P, {profession: 'alchemy', query: 'potion', kinds: ['reputation']}).every(r => data.kinds[r.k] === 'reputation'), true);
});

test('interface : montage par chemin de page pour les 12 métiers FR/EN, sans HTML régénéré', () => {
  const hook = read('wiki/wk-header.js').match(/if \((\/.+\/)\.test\(location\.pathname\)/)[1];
  const re = new RegExp(hook.slice(1, -1));
  for (const p of data.professions) for (const lang of ['fr', 'en']) {
    assert.ok(re.test(`/${p.u[lang]}`), p.u[lang]);
    assert.ok(`/${p.u[lang]}`.endsWith(`/${p.u[lang]}`));
    assert.ok(readFileSync(new URL(`wiki/${p.u[lang]}index.html`, root), 'utf8').includes('<article class="v2-article"'), p.u[lang]);
  }
  for (const other of ['/fr/metiers/recettes-et-plans-avances/', '/fr/metiers/metiers-principaux-secondaires/', '/en/professions/recipes-and-advanced-blueprints/', '/en/professions/professions-primary-secondary/', '/fr/metiers/materiaux-tissus/', '/fr/', '/en/professions/materials-cloth/'])
    assert.ok(!re.test(other), other);
  assert.equal(data.professions.length, 12);
});

test('CSP : aucun script ni style en ligne, aucune API dangereuse, requêtes de même origine seulement', () => {
  const ui = read('wiki/wk-crafting.mjs'), css = read('wiki/wk-crafting.css'), coreSrc = read('wiki/craft-core.mjs');
  for (const src of [ui, coreSrc]) { assert.doesNotMatch(src, /innerHTML|outerHTML|insertAdjacentHTML|document\.write|\beval\(|new Function|setAttribute\(['"]style|\.style\.|<script|https?:\/\//); }
  assert.doesNotMatch(css, /@import|url\(|https?:\/\//);
  assert.equal([...ui.matchAll(/fetch\(/g)].length, 1); assert.ok(ui.includes("fetch(new URL('crafting-data.json?v=46mm3', import.meta.url))"));
  assert.match(ui, /ui-core|craft-core/);
});
