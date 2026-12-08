// V46 MM2 — calculateur de composants et filtres de recettes sur les pages de recettes de chaque métier.
// Vanilla, sans dépendance : lit crafting-data.json (même origine), réutilise le repli de texte et la tolérance aux fautes de la recherche V45.
// Aucune donnée inventée : les champs absents du client sont omis ; les alternatives « A ou B » sont laissées au choix du joueur.
import {prepareCraft, filterRecipes, computeBasket, sanitizeBasket, sortTotals, materialName, basketText, clampQty, SKILL_BRACKETS} from './craft-core.mjs?v=46mm2';

const ROOT = new URL('./', import.meta.url);
const STORE = 'wk-craft-v1', PAGE = 25;
const lang = document.documentElement.lang === 'en' ? 'en' : 'fr';
const T = {
  fr: {title: 'Calculateur de composants et filtres', note: 'Recettes, compétences et composants : client Forever 1.60.1.70862. Ce n’est pas une publication officielle de Blizzard. Les champs absents du client sont omis.',
    search: 'Rechercher une recette (français ou anglais)', prof: 'Métier', allProf: 'Tous les métiers', skill: 'Compétence', skillMin: 'De', skillMax: 'À', allSkill: 'Toutes', origin: 'Origine de la recette',
    kinds: {trainer: 'Formateur', reputation: 'Réputation', quest: 'Quête', drop: 'Butin', vendor: 'Vendeur', 'recipe-item': 'Objet recette', unknown: ''},
    loading: 'Chargement des recettes…', error: 'Données indisponibles.', count: (n, m) => `${n} recette${n > 1 ? 's' : ''}${m < n ? `, ${m} affichée${m > 1 ? 's' : ''}` : ''}`, none: 'Aucune recette ne correspond à ces filtres.',
    more: 'Afficher plus', add: 'Ajouter au calcul', added: 'Ajouté au calcul', inList: 'Voir dans la liste du métier', skillOf: n => (n == null ? '' : `Compétence ${n}`), source: 'Origine', notStated: '',
    comps: 'Composants', compsNone: '', or: ' ou ', calc: 'Mon calcul', calcEmpty: 'Aucune recette ajoutée. Ajoutez des recettes depuis la liste ci-dessous pour obtenir le total des composants.',
    qty: 'Quantité', minus: 'Moins', plus: 'Plus', remove: 'Retirer', choose: 'Choix du composant', totals: 'Composants à rassembler', pending: 'À choisir : ces composants ne sont pas comptés tant que vous n’avez pas choisi.',
    unknown: 'Sans composants dans le client : ', copy: 'Copier la liste', copied: 'Liste copiée', clear: 'Vider le calcul', cleared: 'Calcul vidé'},
  en: {title: 'Component calculator and filters', note: 'Recipes, skills and components: Forever client 1.60.1.70862. This is not an official Blizzard publication. Fields absent from the client are omitted.',
    search: 'Search a recipe (French or English)', prof: 'Profession', allProf: 'All professions', skill: 'Skill', skillMin: 'From', skillMax: 'To', allSkill: 'All', origin: 'Recipe origin',
    kinds: {trainer: 'Trainer', reputation: 'Reputation', quest: 'Quest', drop: 'Drop', vendor: 'Vendor', 'recipe-item': 'Recipe item', unknown: ''},
    loading: 'Loading recipes…', error: 'Data unavailable.', count: (n, m) => `${n} recipe${n > 1 ? 's' : ''}${m < n ? `, ${m} shown` : ''}`, none: 'No recipe matches these filters.',
    more: 'Show more', add: 'Add to calculation', added: 'Added to calculation', inList: 'See in the profession list', skillOf: n => (n == null ? '' : `Skill ${n}`), source: 'Origin', notStated: '',
    comps: 'Components', compsNone: '', or: ' or ', calc: 'My calculation', calcEmpty: 'No recipe added yet. Add recipes from the list below to get the total components.',
    qty: 'Quantity', minus: 'Less', plus: 'More', remove: 'Remove', choose: 'Component choice', totals: 'Components to gather', pending: 'To choose: these components are not counted until you choose.',
    unknown: 'No components in the client for: ', copy: 'Copy the list', copied: 'List copied', clear: 'Clear the calculation', cleared: 'Calculation cleared'},
}[lang];
const PROF = {fr: {alchemy: 'Alchimie', blacksmithing: 'Forge', enchanting: 'Enchantement', engineering: 'Ingénierie', leatherworking: 'Travail du cuir', tailoring: 'Couture', cooking: 'Cuisine', 'first-aid': 'Secourisme', fishing: 'Pêche', mining: 'Minage', herbalism: 'Herboristerie', skinning: 'Dépeçage'},
  en: {alchemy: 'Alchemy', blacksmithing: 'Blacksmithing', enchanting: 'Enchanting', engineering: 'Engineering', leatherworking: 'Leatherworking', tailoring: 'Tailoring', cooking: 'Cooking', 'first-aid': 'First Aid', fishing: 'Fishing', mining: 'Mining', herbalism: 'Herbalism', skinning: 'Skinning'}}[lang];

function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) { if (v === false || v == null) continue; if (k === 'text') el.textContent = v; else el.setAttribute(k, v === true ? '' : v); }
  for (const kid of kids.flat()) if (kid != null) el.append(kid);
  return el;
}
const chip = (label, key, pressed, extra = {}) => h('button', {type: 'button', class: 'wk-dfilter', 'data-key': key, 'aria-pressed': String(!!pressed), text: label, ...extra});

async function start() {
  const article = document.querySelector('article.v2-article');
  if (!article || document.getElementById('calculateur')) return;
  const path = location.pathname.replace(/index\.html$/, '');
  let data;
  const panel = h('section', {class: 'article-section wk-craft', id: 'calculateur', 'aria-labelledby': 'calculateur-title'}, h('h2', {id: 'calculateur-title', text: T.title}), h('p', {class: 'wk-craft-note', text: T.loading}));
  const anchor = article.querySelector('#lire-cette-liste') ?? article.querySelector('#en-bref');
  if (anchor) anchor.after(panel); else article.prepend(panel);
  const css = h('link', {rel: 'stylesheet', href: new URL('wk-crafting.css?v=491e32', import.meta.url).href}); if (!document.querySelector('link[href*="wk-site.css"]')) document.head.append(css);  /* étape 22 */
  if (document.querySelector('link[href*="wk-site.css"]')) document.body.classList.add('wk-css-tools'); else document.head.append(h('link', {rel: 'stylesheet', href: new URL('wk-tools.css?v=491e21', import.meta.url).href}));  /* étape 22 */
  if (!document.querySelector('script[src*="wk-elite-shell.js"]')) document.body.append(h('script', {src: new URL('wk-elite-shell.js?v=491e18', import.meta.url).href}));
  try { data = await (await fetch(new URL('crafting-data.json?v=46mm3', import.meta.url))).json(); } catch { panel.querySelector('.wk-craft-note').textContent = T.error; return; }
  const own = data.professions.findIndex(p => path.endsWith(`/${p.u[lang]}`));
  if (own < 0) { panel.remove(); return; }
  const P = prepareCraft(data), ownId = data.professions[own].id;
  const tab = document.querySelector('.v39-tabs ul'); if (tab) { const li = h('li', {}, h('a', {href: '#calculateur', text: lang === 'en' ? 'Calculator' : 'Calculateur'})); const first = [...tab.children].find(x => x.querySelector('a[href^="#competence"]')); first ? first.before(li) : tab.append(li); }

  const state = {profession: ownId, query: '', skillMin: null, skillMax: null, kinds: new Set(), shown: PAGE, basket: []};
  try { state.basket = sanitizeBasket(P, JSON.parse(localStorage.getItem(STORE) || '[]')); } catch { /* stockage indisponible */ }
  const save = () => { try { localStorage.setItem(STORE, JSON.stringify(state.basket)); } catch { /* ignoré */ } };

  const status = h('p', {class: 'wk-craft-status', role: 'status', 'aria-live': 'polite'});
  const input = h('input', {type: 'search', id: 'wk-craft-q', class: 'wk-craft-input', autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false', enterkeyhint: 'search'});
  const mkNum = (id, min) => h('input', {type: 'number', inputmode: 'numeric', id, class: 'wk-craft-input', min: '1', max: '375', step: '1', 'aria-label': `${T.skill} — ${min ? T.skillMin : T.skillMax}`});
  const minIn = mkNum('wk-craft-min', true), maxIn = mkNum('wk-craft-max', false);
  const group = (legend, ...kids) => h('fieldset', {class: 'wk-craft-group'}, h('legend', {text: legend}), ...kids);
  const profChips = h('div', {class: 'wk-dfilters'}), skillChips = h('div', {class: 'wk-dfilters'}), kindChips = h('div', {class: 'wk-dfilters'});
  profChips.append(chip(T.allProf, 'p:', false)); data.professions.forEach(p => profChips.append(chip(PROF[p.id], `p:${p.id}`, false)));
  skillChips.append(chip(T.allSkill, 's:all', false)); SKILL_BRACKETS.forEach(([a, b]) => skillChips.append(chip(b === 375 ? `${a}+` : `${a}–${b}`, `s:${a}-${b}`, false)));
  Object.keys(T.kinds).forEach(k => kindChips.append(chip(T.kinds[k], `k:${k}`, false)));
  const form = h('form', {class: 'wk-craft-filters', role: 'search'}, h('label', {for: 'wk-craft-q', text: T.search}), input,
    group(T.prof, profChips), group(T.skill, h('div', {class: 'wk-craft-range'}, h('label', {for: 'wk-craft-min', text: T.skillMin}), minIn, h('label', {for: 'wk-craft-max', text: T.skillMax}), maxIn), skillChips), group(T.origin, kindChips));
  form.addEventListener('submit', e => e.preventDefault());
  const basketBox = h('div', {class: 'wk-craft-basket'}), list = h('ul', {class: 'wk-craft-list'}), more = h('button', {type: 'button', class: 'wk-dmore', 'data-key': 'more', text: T.more, hidden: true});
  panel.querySelector('.wk-craft-note').textContent = T.note;
  panel.append(form, status, basketBox, list, more);

  const pageHref = (u, a) => { const url = new URL(u + '#' + a, ROOT); return url.pathname + url.hash; };
  const matHref = itemId => { const m = data.materials[String(itemId)]; return m ? pageHref(data.matPages[m.p][lang], `mat-${itemId}`) : null; };
  const rName = r => (lang === 'en' ? r.e : r.f), rOther = r => (lang === 'en' ? r.f : r.e);
  const matLabel = (itemId, qty) => `${qty}× ${materialName(data, itemId, lang)}`;
  const reagentLine = r => (r.r == null ? T.compsNone : r.r.map(opts => opts.map(([id, q]) => matLabel(id, q)).join(T.or)).join(', '));

  function syncChips() {
    for (const b of form.querySelectorAll('button[data-key]')) {
      const [t, v] = [b.dataset.key[0], b.dataset.key.slice(2)];
      b.setAttribute('aria-pressed', String(t === 'p' ? state.profession === v : t === 'k' ? state.kinds.has(v) : v === 'all' ? state.skillMin == null && state.skillMax == null : v === `${state.skillMin}-${state.skillMax}`));
    }
  }
  function renderResults() {
    const all = filterRecipes(P, {query: state.query, profession: state.profession, skillMin: state.skillMin, skillMax: state.skillMax, kinds: [...state.kinds], lang});
    const shown = all.slice(0, state.shown);
    status.textContent = all.length ? T.count(all.length, shown.length) : T.none;
    list.replaceChildren(...shown.map(r => {
      const kind = data.kinds[r.k], src = lang === 'en' ? r.se : r.sf;
      const here = data.professions[r.p].id === ownId;
      return h('li', {class: 'wk-craft-card'},
        h('p', {class: 'wk-craft-name'}, h('strong', {text: rName(r)}), ' ', h('span', {class: 'wk-craft-alt', lang: lang === 'en' ? 'fr' : 'en', text: rOther(r)})),
        h('ul', {class: 'wk-craft-tags'}, h('li', {class: 'v41-tag', text: PROF[data.professions[r.p].id]}), ...(T.skillOf(r.s) ? [h('li', {class: 'v41-tag', text: T.skillOf(r.s)})] : []),
          ...((() => { const srcText = kind === 'unknown' ? T.notStated : `${T.kinds[kind] || ''}${src ? ` — ${src}` : ''}`; return srcText ? [h('li', {class: 'v41-tag', text: `${T.source} : ${srcText}`})] : []; })())),
        ...(reagentLine(r) ? [h('p', {class: 'wk-craft-comps'}, h('b', {text: `${T.comps} : `}), reagentLine(r))] : []),
        h('div', {class: 'wk-craft-actions'}, chip(T.add, `add:${r.i}`, false, {'aria-label': `${T.add} : ${rName(r)}`, 'aria-pressed': null}),
          h('a', {class: 'wk-craft-link', href: here ? `#${lang === 'en' ? r.ae : r.af}` : pageHref(data.professions[r.p].u[lang], lang === 'en' ? r.ae : r.af), text: T.inList})));
    }));
    more.hidden = all.length <= shown.length;
  }
  function renderBasket() {
    const res = computeBasket(P, state.basket);
    if (!state.basket.length) { basketBox.replaceChildren(h('h3', {text: T.calc}), h('p', {class: 'wk-craft-empty', text: T.calcEmpty})); return; }
    const pendingBySlot = new Map(res.pending.map(p => [`${p.id}|${p.slot}`, p]));
    const entries = state.basket.map(e => {
      const r = P.byId.get(e.id).recipe, key = encodeURIComponent(e.id);
      const picks = (r.r ?? []).map((opts, slot) => opts.length < 2 ? null : h('div', {class: 'wk-craft-pick', role: 'group', 'aria-label': `${T.choose} — ${rName(r)}`},
        opts.map(([id, q], o) => chip(matLabel(id, q * e.qty), `pick:${key}:${slot}:${o}`, e.choices[slot] === o)))).filter(Boolean);
      return h('li', {class: 'wk-craft-entry'},
        h('p', {class: 'wk-craft-name'}, h('strong', {text: rName(r)})),
        h('div', {class: 'wk-craft-qty'}, h('button', {type: 'button', class: 'wk-dfilter', 'data-key': `dec:${key}`, 'aria-label': `${T.minus} : ${rName(r)}`, text: '−'}),
          h('input', {type: 'number', inputmode: 'numeric', class: 'wk-craft-input wk-craft-qty-in', min: '1', max: '999', value: String(e.qty), 'data-key': `qty:${key}`, 'aria-label': `${T.qty} : ${rName(r)}`}),
          h('button', {type: 'button', class: 'wk-dfilter', 'data-key': `inc:${key}`, 'aria-label': `${T.plus} : ${rName(r)}`, text: '+'}),
          h('button', {type: 'button', class: 'wk-dfilter', 'data-key': `del:${key}`, 'aria-label': `${T.remove} : ${rName(r)}`, text: T.remove})), picks);
    });
    const totals = sortTotals(data, res.totals, lang).map(t => { const href = matHref(t.itemId), label = matLabel(t.itemId, t.qty); return h('li', {}, href ? h('a', {href, text: label}) : label); });
    const out = [h('h3', {text: T.calc}), h('ul', {class: 'wk-craft-entries'}, entries), h('h4', {text: T.totals}), totals.length ? h('ul', {class: 'wk-craft-totals'}, totals) : h('p', {class: 'wk-craft-empty', text: '—'})];
    if (res.pending.length) out.push(h('p', {class: 'wk-craft-pending', text: T.pending}), h('ul', {class: 'wk-craft-totals'}, res.pending.map(p => h('li', {text: p.options.map(o => matLabel(o.itemId, o.qty)).join(T.or)}))));
    if (res.unknown.length) out.push(h('p', {class: 'wk-craft-pending', text: T.unknown + res.unknown.map(id => rName(P.byId.get(id).recipe)).join(', ')}));
    const tools = h('div', {class: 'wk-craft-tools'}, h('button', {type: 'button', class: 'wk-dfilter', 'data-key': 'clear', text: T.clear}));
    if (navigator.clipboard?.writeText) tools.prepend(h('button', {type: 'button', class: 'wk-dfilter', 'data-key': 'copy', text: T.copy}));
    out.push(tools);
    basketBox.replaceChildren(...out);
  }
  const refocus = key => { if (key) basketBox.querySelector(`[data-key="${CSS.escape(key)}"]`)?.focus(); };
  const mutate = (key, fn) => { fn(); state.basket = sanitizeBasket(P, state.basket); save(); renderBasket(); refocus(key); };
  const find = id => state.basket.find(e => e.id === id);

  let timer = 0;
  const refresh = () => { state.shown = PAGE; syncChips(); renderResults(); };
  input.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(() => { state.query = input.value; refresh(); }, 120); });
  const readSkill = () => { const n = v => (v === '' || !Number.isFinite(Number(v)) ? null : Math.min(375, Math.max(1, Math.trunc(Number(v))))); state.skillMin = n(minIn.value); state.skillMax = n(maxIn.value); refresh(); };
  minIn.addEventListener('change', readSkill); maxIn.addEventListener('change', readSkill);
  form.addEventListener('click', e => {
    const b = e.target.closest('button[data-key]'); if (!b) return;
    const [t, v] = [b.dataset.key[0], b.dataset.key.slice(2)];
    if (t === 'p') state.profession = v;
    else if (t === 'k') state.kinds.has(v) ? state.kinds.delete(v) : state.kinds.add(v);
    else if (v === 'all') { state.skillMin = state.skillMax = null; } else { [state.skillMin, state.skillMax] = v.split('-').map(Number); }
    minIn.value = state.skillMin ?? ''; maxIn.value = state.skillMax ?? '';
    refresh();
  });
  more.addEventListener('click', () => { state.shown += PAGE; renderResults(); });
  list.addEventListener('click', e => {
    const b = e.target.closest('button[data-key^="add:"]'); if (!b) return;
    const id = b.dataset.key.slice(4);
    const had = find(id); mutate(null, () => { if (had) had.qty += 1; else state.basket.push({id, qty: 1, choices: {}}); });
    status.textContent = `${T.added} : ${rName(P.byId.get(id).recipe)}`;
  });
  basketBox.addEventListener('click', async e => {
    const b = e.target.closest('button[data-key]'); if (!b) return;
    const key = b.dataset.key, [op, id, slot, opt] = key.split(':'), entry = id && find(decodeURIComponent(id));
    if (op === 'inc') mutate(key, () => { entry.qty = clampQty(entry.qty + 1); });
    else if (op === 'dec') mutate(key, () => { entry.qty = clampQty(entry.qty - 1); });
    else if (op === 'del') mutate(null, () => { state.basket = state.basket.filter(x => x !== entry); });
    else if (op === 'pick') mutate(key, () => { if (entry.choices[slot] === Number(opt)) delete entry.choices[slot]; else entry.choices[slot] = Number(opt); });
    else if (op === 'clear') { mutate(null, () => { state.basket = []; }); status.textContent = T.cleared; }
    else if (op === 'copy') { try { await navigator.clipboard.writeText(basketText(P, state.basket, lang)); status.textContent = T.copied; } catch { /* refusé par le navigateur */ } }
  });
  basketBox.addEventListener('change', e => {
    const i = e.target.closest('input[data-key^="qty:"]'); if (!i) return;
    const entry = find(decodeURIComponent(i.dataset.key.slice(4)));
    mutate(i.dataset.key, () => { entry.qty = clampQty(i.value); });
  });
  syncChips(); renderBasket(); renderResults();
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, {once: true}); else start();
