// V46 MM2 — cœur du calculateur de composants et des filtres de recettes. Fonctions pures, sans DOM, sans réseau.
// Données : crafting-data.json (dérivé de pipeline/data/professions/professions-v46.json). Rien n'est deviné :
// un composant « A ou B » reste un choix de l'utilisateur ; une recette sans composant publié est signalée, jamais comptée.
import {foldSearch, fuzzyTerms} from './ui-core.mjs?v=45mm3';

export const MAX_QTY = 999;
export const SKILL_BRACKETS = Object.freeze([[1, 75], [76, 150], [151, 225], [226, 300], [301, 375]]);

export function clampQty(value) {
  const n = Math.trunc(Number(value));
  return Number.isFinite(n) ? Math.min(MAX_QTY, Math.max(1, n)) : 1;
}

/** Index de recherche : noms FR et EN repliés (accents, casse) + vocabulaire pour la tolérance aux fautes (même moteur que la recherche V45). */
export function prepareCraft(data) {
  const byId = new Map(), counts = new Map();
  const recipes = data.recipes.map((recipe, order) => {
    const fold = foldSearch(`${recipe.f} ${recipe.e}`);
    for (const word of new Set(fold.split(' '))) if (word.length >= 3) counts.set(word, (counts.get(word) ?? 0) + 1);
    const prepared = {recipe, fold, order};
    byId.set(recipe.i, prepared);
    return prepared;
  });
  return {data, recipes, byId, vocab: [...counts].map(([word, count]) => ({word, count}))};
}

/** Termes de la requête : chaque terme doit se retrouver (ET). Un terme absent du vocabulaire est corrigé par fuzzyTerms (comme la recherche). */
export function queryTerms(prepared, query) {
  return foldSearch(query).split(' ').filter(Boolean).map(term => {
    if (prepared.vocab.some(item => item.word.includes(term))) return [term];
    const near = fuzzyTerms(prepared.vocab, term, 4);
    return near.length ? near : [term];
  });
}

/**
 * Filtre les recettes. profession : id de métier ou '' (tous) ; skillMin / skillMax : bornes incluses (null = pas de borne) ;
 * kinds : ensemble de types d'origine (vide = tous). Une recette sans compétence publiée est exclue dès qu'une borne est posée.
 */
export function filterRecipes(prepared, {query = '', profession = '', skillMin = null, skillMax = null, kinds = [], lang = 'fr'} = {}) {
  const terms = queryTerms(prepared, query), wanted = new Set(kinds), {data} = prepared;
  const profIndex = profession ? data.professions.findIndex(p => p.id === profession) : -1;
  const hasRange = skillMin != null || skillMax != null;
  const found = prepared.recipes.filter(({recipe, fold}) => {
    if (profession && recipe.p !== profIndex) return false;
    if (hasRange && (recipe.s == null || (skillMin != null && recipe.s < skillMin) || (skillMax != null && recipe.s > skillMax))) return false;
    if (wanted.size && !wanted.has(data.kinds[recipe.k])) return false;
    return terms.every(alternatives => alternatives.some(term => fold.includes(term)));
  });
  const name = recipe => (lang === 'en' ? recipe.e : recipe.f);
  return found.sort((a, b) => (a.recipe.s ?? 1e9) - (b.recipe.s ?? 1e9) || name(a.recipe).localeCompare(name(b.recipe), lang) || a.order - b.order).map(item => item.recipe);
}

/** Panier : [{id, qty, choices: {numéroEmplacement: numéroOption}}]. Retire les recettes inconnues, borne les quantités et les choix. */
export function sanitizeBasket(prepared, basket) {
  const seen = new Set(), out = [];
  for (const entry of Array.isArray(basket) ? basket : []) {
    const item = entry && typeof entry.id === 'string' ? prepared.byId.get(entry.id) : null;
    if (!item || seen.has(entry.id)) continue;
    seen.add(entry.id);
    const slots = item.recipe.r ?? [], choices = {};
    for (const [slot, option] of Object.entries(entry.choices ?? {})) {
      const s = Number(slot), o = Number(option);
      if (Number.isInteger(s) && Number.isInteger(o) && slots[s] && slots[s].length > 1 && o >= 0 && o < slots[s].length) choices[s] = o;
    }
    out.push({id: entry.id, qty: clampQty(entry.qty), choices});
  }
  return out;
}

/**
 * Calcul. totals : composants certains (obligatoires + alternatives déjà choisies), cumulés par objet.
 * pending : emplacements « A ou B » sans choix — chaque option avec sa quantité totale, NON ajoutée aux totaux.
 * unknown : recettes dont les composants ne sont pas publiés (non comptées).
 */
export function computeBasket(prepared, basket) {
  const totals = new Map(), pending = [], unknown = [];
  for (const entry of sanitizeBasket(prepared, basket)) {
    const {recipe} = prepared.byId.get(entry.id);
    if (recipe.r == null) { unknown.push(entry.id); continue; }
    recipe.r.forEach((options, slot) => {
      if (options.length === 1 || entry.choices[slot] != null) {
        const [itemId, qty] = options[options.length === 1 ? 0 : entry.choices[slot]];
        totals.set(itemId, (totals.get(itemId) ?? 0) + qty * entry.qty);
      } else pending.push({id: entry.id, slot, options: options.map(([itemId, qty]) => ({itemId, qty: qty * entry.qty}))});
    });
  }
  return {totals: [...totals].map(([itemId, qty]) => ({itemId, qty})), pending, unknown};
}

/** Nom d'un matériau ; le client ne donne pas le nom de 22 objets : libellé identique à celui des fiches du wiki. */
export function materialName(data, itemId, lang = 'fr') {
  const m = data.materials[String(itemId)], name = m && (lang === 'en' ? m.e : m.f);
  return name || (lang === 'en' ? `item #${itemId} (name unreadable)` : `objet n° ${itemId} (nom non lisible)`);
}

export function sortTotals(data, totals, lang = 'fr') {
  return [...totals].sort((a, b) => materialName(data, a.itemId, lang).localeCompare(materialName(data, b.itemId, lang), lang));
}

/** Liste copiable (texte brut) : certains, puis choix en attente, puis recettes sans composants publiés. */
export function basketText(prepared, basket, lang = 'fr') {
  const {data} = prepared, res = computeBasket(prepared, basket), L = lang === 'en';
  const name = id => { const {recipe} = prepared.byId.get(id); return L ? recipe.e : recipe.f; };
  const lines = [];
  for (const entry of sanitizeBasket(prepared, basket)) lines.push(`${entry.qty}× ${name(entry.id)}`);
  lines.push('');
  for (const t of sortTotals(data, res.totals, lang)) lines.push(`${t.qty}× ${materialName(data, t.itemId, lang)}`);
  for (const p of res.pending) lines.push(`${L ? 'To choose' : 'À choisir'} (${name(p.id)}) : ${p.options.map(o => `${o.qty}× ${materialName(data, o.itemId, lang)}`).join(L ? ' or ' : ' ou ')}`);
  for (const id of res.unknown) lines.push(`${name(id)} : ${L ? 'components not stated' : 'composants non indiqués'}`);
  return lines.join('\n');
}
