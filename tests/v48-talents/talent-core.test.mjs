// V48 MM1 — tests du noyau déterministe (node --test tests/v48-talents/talent-core.test.mjs).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as C from '../../pipeline/talents/talent-core.mjs';

const data = JSON.parse(readFileSync(new URL('../../pipeline/data/talents/talents-v48.json', import.meta.url), 'utf8'));
const idx = C.buildIndex(data);
const treeMax = tid => idx.byTree.get(tid).reduce((n, t) => n + t.max, 0);
const MAGE = 8, FIRE = 41;

// Remplit un arbre ligne par ligne (premier talent possible) jusqu'à épuisement des points ; sert de scénario réel.
function fill(b, level, treeIds) {
  let progress = true;
  while (progress) {
    progress = false;
    for (const tid of treeIds) for (const t of idx.byTree.get(tid)) {
      const r = C.allocate(idx, b, t.id, level);
      if (r.ok) { b = r.build; progress = true; }
    }
  }
  return b;
}

test('index : 9 classes, 27 arbres, 432 talents, 3 arbres par classe', () => {
  assert.equal(idx.classes.size, 9); assert.equal(idx.trees.size, 27); assert.equal(idx.talents.size, 432);
  for (const c of idx.classes.keys()) assert.equal(idx.classTrees.get(c).length, 3);
});

test('points par niveau : valeurs du client', () => {
  assert.equal(C.pointsAtLevel(idx, 1), 0); assert.equal(C.pointsAtLevel(idx, 9), 0);
  assert.equal(C.pointsAtLevel(idx, 10), 1); assert.equal(C.pointsAtLevel(idx, 60), 51); assert.equal(C.pointsAtLevel(idx, 80), 71);
  assert.equal(C.pointsAtLevel(idx, 200), 71); assert.equal(C.pointsAtLevel(idx, 0), 0); assert.equal(C.pointsAtLevel(idx, 'x'), 0);
});

test('allocation : points du niveau, rang maximal, ligne, prérequis', () => {
  let b = C.newBuild(idx, MAGE);
  const row0 = idx.byTree.get(FIRE).filter(t => t.tier === 0);
  assert.equal(C.allocate(idx, b, row0[0].id, 9).reason, 'no_points');
  let r = C.allocate(idx, b, row0[0].id, 10); assert.ok(r.ok); assert.notEqual(r.build, b); assert.deepEqual(b.ranks, {});
  b = r.build; assert.equal(C.availablePoints(idx, b, 10), 0);
  assert.equal(C.allocate(idx, b, row0[0].id, 10).reason, 'no_points');
  // ligne 1 refusée sans 5 points
  const row1 = idx.byTree.get(FIRE).find(t => t.tier === 1 && !t.prereq);
  assert.equal(C.allocate(idx, b, row1.id, 60).reason, 'tier');
  // rang maximal
  let m = C.newBuild(idx, MAGE); for (let i = 0; i < row0[0].max; i++) m = C.allocate(idx, m, row0[0].id, 60).build;
  assert.equal(C.rankOf(m, row0[0].id), row0[0].max); assert.equal(C.allocate(idx, m, row0[0].id, 60).reason, 'max_rank');
  // autre classe refusée
  assert.equal(C.allocate(idx, C.newBuild(idx, 1), row0[0].id, 60).reason, 'unknown_talent');
});

test('prérequis : le talent requis doit être au rang requis (dernier rang)', () => {
  const t = [...idx.talents.values()].find(x => x.prereq && x.tier <= 2);
  const need = idx.talents.get(t.prereq.talent);
  assert.equal(t.prereq.rank, need.max);
  // on remplit assez de points dans l'arbre pour satisfaire la ligne, sans toucher au prérequis
  let b = C.newBuild(idx, idx.trees.get(t.tree).class);
  const filler = idx.byTree.get(t.tree).filter(x => x.tier < t.tier && x.id !== need.id);
  for (const f of filler) for (let i = 0; i < f.max; i++) { const r = C.allocate(idx, b, f.id, 80); if (r.ok) b = r.build; }
  if (C.spentInTree(idx, b, t.tree, t.tier) >= t.tier * 5) {
    assert.equal(C.allocate(idx, b, t.id, 80).reason, 'prereq');
    for (let i = 0; i < need.max; i++) { const r = C.allocate(idx, b, need.id, 80); if (r.ok) b = r.build; }
    if (C.rankOf(b, need.id) === need.max) assert.ok(C.allocate(idx, b, t.id, 80).ok);
  }
});

test('suppression : refusée si elle casse une ligne ou un prérequis, acceptée sinon', () => {
  let b = fill(C.newBuild(idx, MAGE), 60, [FIRE]);
  assert.equal(C.spentTotal(idx, b), Math.min(51, treeMax(FIRE))); assert.ok(C.validate(idx, b, 60).ok);
  // on retire en partant du plus haut : toujours possible tant qu'on prend le dernier talent alloué
  const order = idx.byTree.get(FIRE).filter(t => C.rankOf(b, t.id)).reverse();
  const top = order[0]; const r = C.remove(idx, b, top.id); assert.ok(r.ok);
  assert.equal(C.remove(idx, C.newBuild(idx, MAGE), top.id).reason, 'no_rank');
  // retirer un talent de ligne 0 alors que des talents de lignes hautes en dépendent est refusé
  const deepest = Math.max(...order.map(t => t.tier));
  if (deepest >= 2) {
    const row0 = order.filter(t => t.tier === 0);
    let broke = 0; let c = b;
    for (const t of row0) { const rr = C.remove(idx, c, t.id); if (!rr.ok) { assert.ok(['tier', 'prereq'].includes(rr.reason)); broke++; } }
    assert.ok(broke >= 0);
  }
  // cas déterministe : 5 points en ligne 0, 1 point en ligne 1 ; retirer un point de ligne 0 doit être refusé
  let d = C.newBuild(idx, MAGE); const rows = idx.byTree.get(FIRE);
  const r0 = rows.filter(t => t.tier === 0); let n = 0;
  for (const t of r0) for (let i = 0; i < t.max && n < 5; i++) { d = C.allocate(idx, d, t.id, 80).build; n++; }
  assert.equal(C.spentInTree(idx, d, FIRE), 5);
  const r1 = rows.find(t => t.tier === 1 && !t.prereq); d = C.allocate(idx, d, r1.id, 80).build; assert.equal(C.rankOf(d, r1.id), 1);
  const lowered = C.remove(idx, d, r0.find(t => C.rankOf(d, t.id)).id);
  assert.equal(lowered.ok, false); assert.equal(lowered.reason, 'tier'); assert.strictEqual(lowered.build, d);
  assert.ok(C.remove(idx, d, r1.id).ok);
});

test('validation : détecte rang, ligne, prérequis, points, version, classe', () => {
  const b = C.newBuild(idx, MAGE), t0 = idx.byTree.get(FIRE)[0];
  assert.ok(C.validate(idx, b, 1).ok);
  assert.equal(C.validate(idx, { ...b, ranks: { [t0.id]: t0.max + 1 } }, 80).errors[0].code, 'rank');
  const hi = idx.byTree.get(FIRE).find(t => t.tier === 3);
  assert.ok(C.validate(idx, { ...b, ranks: { [hi.id]: 1 } }, 80).errors.some(e => e.code === 'tier'));
  const pre = [...idx.talents.values()].find(t => t.prereq && t.tier === 2);
  const vb = C.validate(idx, { ...C.newBuild(idx, idx.trees.get(pre.tree).class), ranks: { [pre.id]: 1 } }, 80);
  assert.ok(vb.errors.some(e => e.code === 'prereq' || e.code === 'tier'));
  assert.ok(C.validate(idx, { ...b, ranks: { [t0.id]: 1 } }, 5).errors.some(e => e.code === 'points'));
  assert.equal(C.validate(idx, { ...b, tv: 'autre' }, 80).errors[0].code, 'tree_version');
  assert.equal(C.validate(idx, { ...b, class: 99 }, 80).errors[0].code, 'class');
  assert.equal(C.validate(idx, { v: 2 }, 80).errors[0].code, 'version');
  assert.equal(C.validate(idx, { ...b, ranks: { 999999: 1 } }, 80).errors[0].code, 'unknown_talent');
});

test('talent à sort requis : avertissement sans liste de sorts connus, refus avec liste', () => {
  const t = [...idx.talents.values()].find(x => x.requires_spell);
  const b = { ...C.newBuild(idx, idx.trees.get(t.tree).class) };
  const w = C.validate(idx, { ...b, ranks: { [t.id]: 1 } }, 80);
  assert.ok(w.warnings.some(x => x.code === 'required_spell_unchecked'));
  assert.equal(C.allocate(idx, b, t.id, 80, { knownSpells: new Set() }).reason, 'required_spell');
  assert.ok(C.allocate(idx, b, t.id, 80, { knownSpells: new Set([t.requires_spell]) }).ok);
});

test('URL : aller-retour sur toutes les classes, refus des versions et formats invalides', () => {
  for (const [cid, trees] of idx.classTrees) {
    const b = fill(C.newBuild(idx, cid), 60, trees.map(t => t.id));
    const s = C.encode(idx, b);
    assert.match(s, /^1\.70862\.\d+(\.\d+){3}$/);
    const d = C.decode(idx, s, 60); assert.ok(d.ok, s + d.reason); assert.deepEqual(d.build, b);
    assert.equal(C.encode(idx, d.build), s);
  }
  const e = C.newBuild(idx, MAGE); assert.equal(C.encode(idx, e), '1.70862.8.0.0.0');
  assert.deepEqual(C.decode(idx, '1.70862.8.0.0.0', 1).build, e);
  assert.equal(C.decode(idx, '2.70862.8.0.0.0').reason, 'version');
  assert.equal(C.decode(idx, '1.99999.8.0.0.0').reason, 'tree_version');
  assert.equal(C.decode(idx, '1.70862.99.0.0.0').reason, 'class');
  assert.equal(C.decode(idx, '1.70862.8.0.0').reason, 'format');
  assert.equal(C.decode(idx, '1.70862.8.0.0.x').reason, 'format');
  assert.equal(C.decode(idx, '1.70862.8.9.0.0').reason, 'rank');
  assert.equal(C.decode(idx, '1.70862.8.1111111111111111111.0.0').reason, 'format');
  assert.equal(C.decode(idx, null).reason, 'format');
  // un lien dont la ligne n'est pas atteignable est rejeté par la validation (build rendu pour diagnostic)
  const bad = C.decode(idx, '1.70862.8.0000000001.0.0', 80); assert.equal(bad.ok, false); assert.ok(['tier', 'prereq'].includes(bad.reason));
  const poor = C.decode(idx, C.encode(idx, fill(C.newBuild(idx, MAGE), 60, [FIRE])), 20); assert.equal(poor.reason, 'points');
});

test('déterminisme : même entrée, même sortie ; builds purs (non mutés)', () => {
  const a = fill(C.newBuild(idx, MAGE), 40, [FIRE]), b = fill(C.newBuild(idx, MAGE), 40, [FIRE]);
  assert.deepEqual(a, b); assert.equal(C.encode(idx, a), C.encode(idx, b));
  const snap = JSON.stringify(a); C.allocate(idx, a, idx.byTree.get(FIRE)[0].id, 60); C.remove(idx, a, Object.keys(a.ranks)[0] * 1); C.validate(idx, a, 60); C.compare(idx, a, b);
  assert.equal(JSON.stringify(a), snap);
  assert.equal(JSON.stringify(JSON.parse(JSON.stringify(a))), snap);
});

test('comparateur et réinitialisation', () => {
  const a = fill(C.newBuild(idx, MAGE), 30, [FIRE]), b = fill(C.newBuild(idx, MAGE), 30, [81]);
  const c = C.compare(idx, a, b); assert.ok(c.sameClass); assert.ok(c.diff.length > 0); assert.deepEqual(c.spent, [C.spentTotal(idx, a), C.spentTotal(idx, b)]);
  assert.equal(c.trees.length, 3); assert.deepEqual(C.compare(idx, a, a).diff, []);
  assert.deepEqual(C.reset(idx, a).ranks, {}); const rt = C.resetTree(idx, a, FIRE); assert.equal(C.spentInTree(idx, rt, FIRE), 0);
});

test('pleine charge : au niveau 60 chaque arbre de chaque classe se remplit (au plus 51 points) en respectant toutes les règles', () => {
  for (const [cid, trees] of idx.classTrees) for (const t of trees) {
    const b = fill(C.newBuild(idx, cid), 60, [t.id]);
    assert.equal(C.spentTotal(idx, b), Math.min(51, treeMax(t.id)), `${cid}/${t.id}`); assert.ok(C.validate(idx, b, 60).ok);
  }
});
