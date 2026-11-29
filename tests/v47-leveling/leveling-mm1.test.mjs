// V47 MM1 — moteur déterministe du générateur de leveling. Lancer : node --test tests/v47-leveling/leveling-mm1.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {options, validateProfile, recommend, planStages, planDungeons, questFits} from '../../wiki/leveling-core.mjs';

const data = JSON.parse(readFileSync(new URL('../../wiki/leveling-data.json', import.meta.url), 'utf8'));
const deepFreeze = o => { if (o && typeof o === 'object' && !Object.isFrozen(o)) { Object.freeze(o); Object.values(o).forEach(deepFreeze); } return o; };
deepFreeze(data);   // le moteur ne modifie jamais les données
const base = {faction: 'horde', race: 'orc', class: 'warrior', spec: 'arms', from: 1, to: 30, professions: ['mining', 'blacksmithing'], orientation: 'pve', mode: 'group'};
const combos = data.races.flatMap(r => r.classes.map(c => ({faction: r.faction, race: r.id, class: c})));

test('choix cliquables : faction -> race -> classe -> voie, seulement des combinaisons officielles', () => {
  assert.equal(options(data).races.length, 10);
  assert.deepEqual(options(data, {faction: 'horde'}).races.map(r => r.id), ['orc', 'tauren', 'troll', 'undead', 'skyborne-windshaper']);
  assert.deepEqual(options(data, {faction: 'alliance', race: 'night-elf'}).classes.map(c => c.id), ['druid', 'hunter', 'priest', 'rogue', 'warrior']);
  assert.equal(options(data, {faction: 'horde', race: 'tauren', class: 'druid'}).specs.map(s => s.e).join(), 'Balance,Feral Combat,Restoration');
  assert.equal(options(data, {faction: 'horde', race: 'tauren'}).specs.length, 0);
  assert.deepEqual(options(data).levels, {min: 1, max: 60});
  assert.equal(options(data).professions.length, 12);
  assert.equal(combos.length, 56);   // 6+4+7+6+5 (Horde) + 7+6+5+5+5 (Alliance) = couples race/classe des tableaux officiels
});

test('validation : codes d’erreur précis, aucune valeur inventée', () => {
  assert.equal(validateProfile(data, base).ok, true);
  assert.deepEqual(validateProfile(data, {}).errors, ['faction', 'race', 'class', 'level-from', 'level-to']);
  const err = patch => validateProfile(data, {...base, ...patch}).errors;
  assert.deepEqual(err({race: 'human'}), ['race-faction']);
  assert.deepEqual(err({faction: 'alliance', race: 'night-elf', class: 'mage', spec: null}), ['class-race']);
  assert.deepEqual(err({spec: 'fire'}), ['spec']);
  assert.deepEqual(err({from: 0}), ['level-from']); assert.deepEqual(err({to: 61}), ['level-to']); assert.deepEqual(err({from: '12', to: 12}), ['level-order']);
  assert.deepEqual(err({from: 1.5}), ['level-from']); assert.deepEqual(err({from: ''}), ['level-from']); assert.deepEqual(err({to: null}), ['level-to']);
  assert.deepEqual(err({professions: ['mining', 'jewelcrafting']}), ['profession']);
  assert.deepEqual(err({orientation: 'raid'}), ['orientation']); assert.deepEqual(err({mode: 'duo'}), ['mode']);
  const ok = validateProfile(data, {...base, from: '5', to: '10', professions: ['mining', 'mining'], spec: ''});
  assert.deepEqual([ok.profile.v, ok.profile.from, ok.profile.to, ok.profile.professions, ok.profile.spec], [1, 5, 10, ['mining'], null]);
  const ordered = validateProfile(data, {...base}).profile; assert.deepEqual(ordered.professions, ['blacksmithing', 'mining']);
  assert.equal(validateProfile(data, {...base, orientation: undefined, mode: undefined}).profile.mode, 'solo');   // solo / PvE par défaut
});

test('déterministe : même profil => même guide, données jamais modifiées', () => {
  const a = JSON.stringify(recommend(data, base)), b = JSON.stringify(recommend(data, structuredClone(base)));
  assert.equal(a, b);
  const c = JSON.stringify(recommend(data, {...base, professions: ['mining', 'blacksmithing'].reverse()}));
  assert.equal(a, c);
});

test('invariants sur les 56 couples race/classe officiels, niveaux 1→60', () => {
  for (const combo of combos) {
    const r = recommend(data, {...combo, from: 1, to: 60, mode: 'group'});
    assert.equal(r.ok, true, JSON.stringify(combo));
    const side = combo.faction === 'alliance' ? 'a' : 'h';
    let expect = 1;
    for (const s of r.stages) {
      assert.equal(s.from, expect, 'étapes contiguës'); assert.ok(s.to >= s.from); expect = s.to + 1;
      if (!s.zone) { assert.equal(s.quests.length, 0); assert.equal(s.status, 'not-given'); continue; }
      assert.equal(s.zone.capital, false, 'jamais une capitale');
      assert.equal(s.status, 'to-confirm');
      for (const q of s.quests) {
        assert.ok(q[4] === 'b' || q[4] === side, 'jamais une quête de l’autre camp');
        assert.ok(q[2] <= s.to && s.from <= q[3] + data.window.above && s.to >= q[3] - data.window.below);
      }
      assert.deepEqual(s.quests.map(q => q[0]), [...new Set(s.quests.map(q => q[0]))]);
    }
    assert.equal(expect, 60, 'couvre de 1 à 59 (niveau 60 atteint)');
  }
});

test('départ officiel Skyborne : île de Zéphras, niveaux 1–12 ; autres races : zone de départ « non indiquée »', () => {
  for (const [race, faction] of [['skyborne-windshaper', 'horde'], ['skyborne-high-order', 'alliance']]) {
    const r = recommend(data, {faction, race, class: 'druid', from: 1, to: 20});
    assert.equal(r.stages[0].zoneId, 'ile-de-zephras'); assert.ok(r.stages[0].to >= 12); assert.deepEqual(r.notes, []);
  }
  const orc = recommend(data, {...base, from: 1, to: 10});
  assert.deepEqual(orc.notes, ['start-zone-not-given']); assert.ok(data.messages['start-zone-not-given']);
  const skyFrom15 = recommend(data, {faction: 'horde', race: 'skyborne-windshaper', class: 'shaman', from: 15, to: 25});
  assert.notEqual(skyFrom15.stages[0].zoneId, 'ile-de-zephras');   // le départ ne s'applique qu'aux niveaux 1–12
});

test('camps : une zone 100 % Horde n’est jamais proposée à l’Alliance et inversement', () => {
  const only = side => new Set(data.zones.filter(z => z.quests.length && z.quests.every(q => q[4] === side)).map(z => z.id));
  assert.ok(only('h').has('mulgore') && only('a').has('foret-d-elwynn'));
  const used = faction => new Set(combos.filter(c => c.faction === faction).flatMap(c => recommend(data, {...c, from: 1, to: 60}).stages.map(s => s.zoneId)));
  for (const z of only('h')) assert.ok(!used('alliance').has(z), z);
  for (const z of only('a')) assert.ok(!used('horde').has(z), z);
});

test('règle de quête et fourchette réduite : fenêtre de niveaux ±3, niveau minimal respecté', () => {
  const q = [1, 'x', 10, 10, 'b', 100];
  for (const [lvl, ok] of [[9, false], [10, true], [13, true], [14, false]]) assert.equal(questFits(data, q, lvl, 'h'), ok, lvl);
  const hi = [2, 'y', 26, 60, 'b', 1];
  assert.equal(questFits(data, hi, 26, 'a'), false); assert.equal(questFits(data, hi, 57, 'a'), true);
  assert.equal(questFits(data, [3, 'z', 5, 5, 'a', 1], 5, 'h'), false);
  const small = recommend(data, {...base, from: 20, to: 21});
  assert.equal(small.stages.length, 1); assert.equal(small.stages[0].from, 20); assert.equal(small.stages[0].to, 20);
});

test('donjons : en groupe seulement, niveaux publiés seulement, triés ; jamais de donjon sans niveau', () => {
  const solo = recommend(data, {...base, mode: 'solo', from: 1, to: 60});
  assert.deepEqual(solo.dungeons, []);
  const g = planDungeons(data, validateProfile(data, {...base, from: 13, to: 18}).profile);
  assert.ok(g.some(d => d.id === 'hall-of-thanes') && g.every(d => d.levels[0] <= 18 && d.levels[1] >= 13));
  assert.ok(!g.some(d => d.id === 'blackmaw-hold'));
  const all = planDungeons(data, validateProfile(data, {...base, from: 1, to: 60}).profile);
  assert.equal(all.length, 18); assert.ok(all.every(d => d.levels));
  for (const missing of ['razorfen-downs', 'zul-farrak', 'stratholme', 'scholomance']) assert.ok(!all.some(d => d.id === missing));
  assert.deepEqual(all.map(d => d.levels[0]), [...all.map(d => d.levels[0])].sort((a, b) => a - b));
  assert.ok(all.filter(d => d.status === 'official').length === 9 && all.filter(d => d.status === 'to-confirm').every(d => d.basis === 'bosses'));
});

test('sections sans source : « non indiqué » ou « à venir », jamais de contenu inventé', () => {
  const r = recommend(data, {...base, orientation: 'pvp', mode: 'solo'});
  for (const key of ['gear', 'craftables', 'consumables', 'parallel', 'spec', 'pvp']) assert.equal(r.gaps[key].status, 'non-indique', key);
  for (const key of ['components', 'progress']) assert.equal(r.gaps[key].status, 'a-venir', key);
  assert.equal(r.spec.id, 'arms'); assert.equal(r.specPaths.length, 3); assert.ok(!('advice' in r.spec));
  assert.ok(r.pvp.length >= 3 && r.pvp.every(p => p.u));
  assert.deepEqual(r.professions.map(p => p.id), ['blacksmithing', 'mining']);
  const bare = recommend(data, {faction: 'horde', race: 'orc', class: 'warrior', from: 1, to: 10, professions: []});
  assert.ok(!('parallel' in bare.gaps) && !('pvp' in bare.gaps) && !('spec' in bare.gaps)); assert.deepEqual(bare.pvp, []);
  for (const g of Object.values(r.gaps)) assert.ok(g.f.length > 10 && g.e.length > 10);
  const invalid = recommend(data, {...base, to: 1});
  assert.equal(invalid.ok, false); assert.deepEqual(invalid.errors, ['level-order']);
  for (const code of invalid.errors) assert.ok(data.messages[code].f && data.messages[code].e);
});

test('moteur autonome : pas de réseau, pas de hasard, pas d’horloge, pas de DOM, pas d’import', () => {
  const src = readFileSync(new URL('../../wiki/leveling-core.mjs', import.meta.url), 'utf8').replace(/\/\/.*$/gm, '');
  assert.doesNotMatch(src, /\bfetch\(|XMLHttpRequest|Math\.random|Date\.now|new Date|document\.|(?<![.\w])window\.|localStorage|eval\(|new Function|^import /m);
  assert.doesNotMatch(readFileSync(new URL('../../wiki/leveling-data.json', import.meta.url), 'utf8'), /<script|javascript:|eternadex|wowhead/i);
});

test('performance : guide 1→60 pour un profil < 100 ms (médiane)', () => {
  const times = [];
  for (let i = 0; i < 9; i++) { const t = performance.now(); recommend(data, {...base, from: 1, to: 60}); times.push(performance.now() - t); }
  times.sort((a, b) => a - b); console.log('médiane ms', times[4].toFixed(1), 'max', times[8].toFixed(1));
  assert.ok(times[4] < 100);
});
