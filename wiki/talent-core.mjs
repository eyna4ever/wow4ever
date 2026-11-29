// V48 MM1 — noyau déterministe du simulateur de talents (sans DOM, réseau ni aléa ; fonctions pures).
// Les données (talents-v48.json) sont passées en paramètre ; un « build » est un JSON simple { v:1, tv, class, ranks:{ talentId: rang } }.
// Règles : rang max par talent ; prérequis = rang requis du talent requis (client) ; ligne n exige n×tier_points points dans les lignes
// précédentes du même arbre (règle interne de prérequis, paramétrable : opts.tierPoints) ; points disponibles = points du niveau − dépensés.
export const BUILD_VERSION = 1;

export function buildIndex(data) {
  const talents = new Map(), trees = new Map(), classes = new Map(), byTree = new Map();
  for (const c of data.classes) classes.set(c.id, c);
  for (const t of data.trees) { trees.set(t.id, t); byTree.set(t.id, []); }
  for (const t of data.talents) { talents.set(t.id, t); byTree.get(t.tree).push(t); }
  for (const l of byTree.values()) l.sort((a, b) => a.tier - b.tier || a.col - b.col);
  const classTrees = new Map();
  for (const t of data.trees) { if (!classTrees.has(t.class)) classTrees.set(t.class, []); classTrees.get(t.class).push(t); }
  for (const l of classTrees.values()) l.sort((a, b) => a.order - b.order);
  return { data, talents, trees, classes, byTree, classTrees,
           tierPoints: data.rules.tier_points.value, pointsByLevel: data.rules.points_by_level };
}

export function newBuild(idx, classId) {
  if (!idx.classes.has(classId)) throw new RangeError('classe inconnue : ' + classId);
  return { v: BUILD_VERSION, tv: idx.data.tree_version, class: classId, ranks: {} };
}

export const rankOf = (b, id) => b.ranks[id] || 0;
export function pointsAtLevel(idx, level) {
  if (!Number.isInteger(level) || level < 1) return 0;
  const p = idx.pointsByLevel; return p[Math.min(level, p.length) - 1];
}
export function spentInTree(idx, b, treeId, belowTier = Infinity) {
  let s = 0; for (const t of idx.byTree.get(treeId)) if (t.tier < belowTier) s += rankOf(b, t.id); return s;
}
export function spentTotal(idx, b) { let s = 0; for (const id in b.ranks) s += b.ranks[id]; return s; }
export const availablePoints = (idx, b, level) => pointsAtLevel(idx, level) - spentTotal(idx, b);

// Contrôle complet d'un build : renvoie { ok, errors:[{talent, code}], warnings:[…], spent, available? }
export function validate(idx, b, level, opts = {}) {
  const tp = opts.tierPoints ?? idx.tierPoints, errors = [], warnings = [];
  if (!b || b.v !== BUILD_VERSION) return { ok: false, errors: [{ code: 'version' }], warnings, spent: 0 };
  if (b.tv !== idx.data.tree_version) errors.push({ code: 'tree_version' });
  const trees = idx.classTrees.get(b.class);
  if (!trees) return { ok: false, errors: [{ code: 'class' }], warnings, spent: 0 };
  const own = new Set(trees.map(t => t.id));
  for (const id in b.ranks) {
    const t = idx.talents.get(+id), r = b.ranks[id];
    if (!t || !own.has(t.tree)) { errors.push({ talent: +id, code: 'unknown_talent' }); continue; }
    if (!Number.isInteger(r) || r < 0 || r > t.max) { errors.push({ talent: t.id, code: 'rank' }); continue; }
    if (!r) continue;
    if (spentInTree(idx, b, t.tree, t.tier) < t.tier * tp) errors.push({ talent: t.id, code: 'tier' });
    if (t.prereq && rankOf(b, t.prereq.talent) < t.prereq.rank) errors.push({ talent: t.id, code: 'prereq' });
    if (t.requires_spell) { if (opts.knownSpells && !opts.knownSpells.has(t.requires_spell)) errors.push({ talent: t.id, code: 'required_spell' }); else if (!opts.knownSpells) warnings.push({ talent: t.id, code: 'required_spell_unchecked', spell: t.requires_spell }); }
  }
  const spent = spentTotal(idx, b), out = { ok: false, errors, warnings, spent };
  if (level != null) { out.available = pointsAtLevel(idx, level) - spent; if (out.available < 0) errors.push({ code: 'points' }); }
  out.ok = errors.length === 0; return out;
}

function clone(b) { return { v: b.v, tv: b.tv, class: b.class, ranks: { ...b.ranks } }; }
function put(b, id, r) { if (r > 0) b.ranks[id] = r; else delete b.ranks[id]; return b; }
const first = (v) => v.errors.length ? v.errors[0].code : null;

// Ajoute un rang. level (optionnel) : sinon les points ne sont pas limités par le niveau.
export function allocate(idx, b, talentId, level, opts = {}) {
  const t = idx.talents.get(talentId);
  if (!t || !idx.classTrees.get(b.class)?.some(x => x.id === t.tree)) return { ok: false, reason: 'unknown_talent', build: b };
  const r = rankOf(b, talentId);
  if (r >= t.max) return { ok: false, reason: 'max_rank', build: b };
  if (level != null && availablePoints(idx, b, level) < 1) return { ok: false, reason: 'no_points', build: b };
  const tp = opts.tierPoints ?? idx.tierPoints;
  if (spentInTree(idx, b, t.tree, t.tier) < t.tier * tp) return { ok: false, reason: 'tier', build: b };
  if (t.prereq && rankOf(b, t.prereq.talent) < t.prereq.rank) return { ok: false, reason: 'prereq', build: b };
  if (t.requires_spell && opts.knownSpells && !opts.knownSpells.has(t.requires_spell)) return { ok: false, reason: 'required_spell', build: b };
  return { ok: true, reason: null, build: put(clone(b), talentId, r + 1) };
}

// Retire un rang ; refusé si le build restant devient invalide (ligne ou prérequis qui dépendent de ce point).
export function remove(idx, b, talentId, opts = {}) {
  const r = rankOf(b, talentId);
  if (!idx.talents.has(talentId) || r < 1) return { ok: false, reason: 'no_rank', build: b };
  const nb = put(clone(b), talentId, r - 1), v = validate(idx, nb, null, opts);
  if (!v.ok) return { ok: false, reason: first(v), build: b };
  return { ok: true, reason: null, build: nb };
}

export const reset = (idx, b) => newBuild(idx, b.class);
export function resetTree(idx, b, treeId) {
  const nb = clone(b); for (const t of idx.byTree.get(treeId) || []) delete nb.ranks[t.id]; return nb;
}

// Comparateur : différences talent par talent entre deux builds de la même classe.
export function compare(idx, a, b) {
  const ids = new Set([...Object.keys(a.ranks), ...Object.keys(b.ranks)].map(Number)), diff = [];
  for (const id of [...ids].sort((x, y) => x - y)) {
    const ra = rankOf(a, id), rb = rankOf(b, id);
    if (ra !== rb) diff.push({ talent: id, a: ra, b: rb });
  }
  const perTree = t => [a, b].map(x => spentInTree(idx, x, t.id));
  return { sameClass: a.class === b.class, diff, spent: [spentTotal(idx, a), spentTotal(idx, b)],
           trees: (idx.classTrees.get(a.class) || []).map(t => ({ tree: t.id, spent: perTree(t) })) };
}

// URL : « 1.<build client>.<classe>.<arbre1>.<arbre2>.<arbre3> » ; chaque arbre = un chiffre de rang par talent (ordre ligne puis colonne),
// zéros finaux supprimés, « 0 » si vide. Le numéro de version des données (tree_version) est lié au build client ; une version différente est refusée.
export function encode(idx, b) {
  const trees = idx.classTrees.get(b.class);
  const parts = trees.map(t => { const s = idx.byTree.get(t.id).map(x => rankOf(b, x.id)).join('').replace(/0+$/, ''); return s || '0'; });
  return [BUILD_VERSION, idx.data.client_build.split('.').pop(), b.class, ...parts].join('.');
}

export function decode(idx, str, level, opts = {}) {
  const fail = reason => ({ ok: false, reason, build: null });
  if (typeof str !== 'string') return fail('format');
  const p = str.split('.');
  if (p.length < 4 || !/^\d+$/.test(p[0]) || !/^\d+$/.test(p[1]) || !/^\d+$/.test(p[2])) return fail('format');
  if (+p[0] !== BUILD_VERSION) return fail('version');
  if (p[1] !== idx.data.client_build.split('.').pop()) return fail('tree_version');
  const cls = +p[2], trees = idx.classTrees.get(cls);
  if (!trees) return fail('class');
  if (p.length !== 3 + trees.length) return fail('format');
  const b = newBuild(idx, cls);
  for (let i = 0; i < trees.length; i++) {
    const s = p[3 + i], list = idx.byTree.get(trees[i].id);
    if (!/^\d+$/.test(s) || s.length > list.length) return fail('format');
    for (let j = 0; j < s.length; j++) { const r = +s[j]; if (r > list[j].max) return fail('rank'); put(b, list[j].id, r); }
  }
  const v = validate(idx, b, level, opts);
  return v.ok ? { ok: true, reason: null, build: b, validation: v } : { ok: false, reason: first(v), build: b, validation: v };
}
