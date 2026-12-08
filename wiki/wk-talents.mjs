// V48 MM2–MM3 — simulateur de talents (MM3 : comparateur de deux builds, césure des noms sans coupure au milieu d’un mot) (page « Simulateur de talents » / « Talent builder »). Vanilla, sans dépendance, sans réseau hors lecture de talents-data.json (même origine).
// Données : fichiers du client Forever (talents-data.json) ; règles et validation : talent-core.mjs (déterministe). Rien n'est inventé : les champs absents du client sont omis ;
// la règle « points requis par ligne » est une hypothèse interne. Configurations en localStorage seulement, partage par lien (?b=…&l=…).
import * as C from './talent-core.mjs?v=48mm3';

const ROOT = new URL('./', import.meta.url);
const STORE = 'wk-tal-v1', MAX_CFG = 20, LONG_MS = 500;
const lang = document.documentElement.lang === 'en' ? 'en' : 'fr';
const LEVELS = [10, 20, 30, 40, 50, 60];
const T = {
  fr: {
    loading: 'Chargement des talents…', error: 'Données indisponibles.', pickClass: 'Choisis une classe pour afficher ses trois arbres.',
    klass: 'Classe', level: 'Niveau', levelExact: 'Niveau exact (1–%max%)', levelNote: 'Niveau maximal %max% (déduit des donjons officiels).',
    points: (s, a, t) => `Points : ${s} dépensés · ${a} restants (sur ${t})`, over: 'Trop de points dépensés pour ce niveau : retire des points ou monte le niveau.',
    row: (n, pts) => `Ligne ${n} · ${pts} pts requis*`, ruleNote: '* Règle « points requis par ligne » (elle n’est pas dans le client). Un talent demande aussi le dernier rang de son prérequis, comme indiqué par le client.',
    tree: 'Arbre', spent: n => `${n} pt${n > 1 ? 's' : ''}`, resetTree: 'Remettre l’arbre à zéro', reset: 'Tout réinitialiser', share: 'Partager par lien', save: 'Enregistrer', saveName: 'Nom de la configuration',
    saved: 'Configurations enregistrées', savedNone: 'Aucune configuration enregistrée dans ce navigateur.', load: 'Charger', del: 'Supprimer', defName: c => `${c} — build`,
    saveFull: `Maximum ${MAX_CFG} configurations : supprime-en une.`, savedOk: 'Configuration enregistrée dans ce navigateur.', loaded: 'Configuration chargée.', deleted: 'Configuration supprimée.',
    linkReady: 'Lien prêt (copie-le) :', copied: 'Lien copié.', 
    hint: 'Touche un talent pour ajouter un point. Appui long (ou bouton −) pour en retirer un.', panelEmpty: 'Touche un talent pour lire son effet.',
    unnamed: id => `Talent n° ${id}`, rankLine: (i, m) => `Rang ${i}/${m}`, rankMissing: '', ranksNote: 'Certains rangs n’ont pas de sort dans les données du client.',
    partial: 'Certaines valeurs de cette description sont absentes des données du client.',
    pos: (t, c) => `Ligne ${t + 1} · colonne ${c + 1}`, plus: 'Ajouter un point', minus: 'Retirer un point', rank: 'Rang',
    reqs: 'Conditions', reqTier: (n, pts, have) => `Ligne ${n} : ${pts} points dans cet arbre* (tu en as ${have})`, reqPrereq: (nm, r, m, have) => `Requiert « ${nm} » au rang ${r}/${m} (actuel : ${have})`,
    reqSpell: id => `Sort requis n° ${id} : non vérifié ici`, none: 'aucune',
    why: {max_rank: 'Rang maximal atteint.', no_points: 'Plus de point disponible à ce niveau.', tier: 'Pas assez de points dans les lignes précédentes de cet arbre.', prereq: 'Le talent prérequis n’est pas au rang requis.',
      required_spell: 'Sort requis non connu.', unknown_talent: 'Talent inconnu.', no_rank: 'Aucun point à retirer.', tree_version: 'Version des données différente.', version: 'Format du lien non reconnu.',
      format: 'Lien invalide.', rank: 'Rang invalide dans le lien.', class: 'Classe inconnue.', points: 'Plus de points que le niveau n’en permet.'},
    removeBlocked: 'Retrait impossible : un autre talent en dépend (ligne ou prérequis).', badLink: 'Lien de build refusé : ', badSaved: 'Configuration illisible : ',
    recoTitle: 'Builds recommandés', recoText: 'Aucune source officielle ni donnée du client ne fournit de build recommandé : la liste n’est pas affichée.',
    verTitle: 'Données', ver: (d, c) => `Client Forever ${d.client_build} · version des arbres ${d.tree_version} · ${c.classes} classes, ${c.trees} arbres, ${c.talents} talents. Les liens de partage ne valent que pour cette version.`,
    cmpTitle: 'Comparer deux builds', cmpHint: 'Choisis deux configurations enregistrées, le build actuel, ou colle un lien de partage. Un lien collé remplace le choix ci-dessus. Les deux builds doivent être de la même classe.',
    cmpSide: n => 'Build ' + n, cmpCurrent: 'Build actuel', cmpPaste: 'Lien ou code de partage', cmpGo: 'Comparer',
    cmpNeed: 'Choisis ou colle deux builds à comparer.', cmpClass: 'Les deux builds doivent être de la même classe : on ne compare pas des classes différentes.',
    cmpSame: 'Identiques : mêmes rangs dans les trois arbres.', cmpTrees: 'Points par arbre', cmpDiff: 'Différences par talent',
    cmpPts: (a, b) => `${a} pts → ${b} pts`, cmpRank: (a, b, m) => `${a}/${m} → ${b}/${m}`,
    cmpHead: (ca, la, sa, cb, lb, sb) => `${ca} (niv. ${la}, ${sa} pts) vs ${cb} (niv. ${lb}, ${sb} pts)`,
    cmpInvalid: 'Lien ou code refusé : ',
    leveling: 'Générateur de leveling', levelingNote: 'Guide de leveling pour la même classe :',
  },
  en: {
    loading: 'Loading talents…', error: 'Data unavailable.', pickClass: 'Pick a class to show its three trees.',
    klass: 'Class', level: 'Level', levelExact: 'Exact level (1–%max%)', levelNote: 'Maximum level %max% (deduced from the official dungeons).',
    points: (s, a, t) => `Points: ${s} spent · ${a} left (of ${t})`, over: 'Too many points spent for this level: remove points or raise the level.',
    row: (n, pts) => `Row ${n} · ${pts} pts required*`, ruleNote: '* The “points required per row” rule is not in the client. A talent also needs the last rank of its prerequisite, as given by the client.',
    tree: 'Tree', spent: n => `${n} pt${n === 1 ? '' : 's'}`, resetTree: 'Reset this tree', reset: 'Reset everything', share: 'Share by link', save: 'Save', saveName: 'Configuration name',
    saved: 'Saved configurations', savedNone: 'No configuration saved in this browser.', load: 'Load', del: 'Delete', defName: c => `${c} — build`,
    saveFull: `Maximum ${MAX_CFG} configurations: delete one first.`, savedOk: 'Configuration saved in this browser.', loaded: 'Configuration loaded.', deleted: 'Configuration deleted.',
    linkReady: 'Link ready (copy it):', copied: 'Link copied.',
    hint: 'Tap a talent to add a point. Long-press (or the − button) to remove one.', panelEmpty: 'Tap a talent to read its effect.',
    unnamed: id => `Talent #${id}`, rankLine: (i, m) => `Rank ${i}/${m}`, rankMissing: '', ranksNote: 'Some ranks have no spell in the client data.',
    partial: 'Some values in this description are absent from the client data.',
    pos: (t, c) => `Row ${t + 1} · column ${c + 1}`, plus: 'Add a point', minus: 'Remove a point', rank: 'Rank',
    reqs: 'Requirements', reqTier: (n, pts, have) => `Row ${n}: ${pts} points in this tree* (you have ${have})`, reqPrereq: (nm, r, m, have) => `Requires “${nm}” at rank ${r}/${m} (current: ${have})`,
    reqSpell: id => `Required spell #${id}: not checked here`, none: 'none',
    why: {max_rank: 'Maximum rank reached.', no_points: 'No point left at this level.', tier: 'Not enough points in the earlier rows of this tree.', prereq: 'The prerequisite talent is not at the required rank.',
      required_spell: 'Required spell not known.', unknown_talent: 'Unknown talent.', no_rank: 'No point to remove.', tree_version: 'Different data version.', version: 'Link format not recognised.',
      format: 'Invalid link.', rank: 'Invalid rank in the link.', class: 'Unknown class.', points: 'More points than this level allows.'},
    removeBlocked: 'Cannot remove: another talent depends on it (row or prerequisite).', badLink: 'Build link rejected: ', badSaved: 'Unreadable configuration: ',
    recoTitle: 'Recommended builds', recoText: 'No official source or client data provides a recommended build: the list is not shown.',
    verTitle: 'Data', ver: (d, c) => `Forever client ${d.client_build} · tree version ${d.tree_version} · ${c.classes} classes, ${c.trees} trees, ${c.talents} talents. Share links are only valid for this version.`,
    cmpTitle: 'Compare two builds', cmpHint: 'Pick two saved configurations, the current build, or paste a share link. A pasted link overrides the choice above. Both builds must be of the same class.',
    cmpSide: n => 'Build ' + n, cmpCurrent: 'Current build', cmpPaste: 'Share link or code', cmpGo: 'Compare',
    cmpNeed: 'Pick or paste two builds to compare.', cmpClass: 'Both builds must be of the same class: different classes cannot be compared.',
    cmpSame: 'Identical: the same ranks in all three trees.', cmpTrees: 'Points per tree', cmpDiff: 'Differences per talent',
    cmpPts: (a, b) => `${a} pts → ${b} pts`, cmpRank: (a, b, m) => `${a}/${m} → ${b}/${m}`,
    cmpHead: (ca, la, sa, cb, lb, sb) => `${ca} (lvl ${la}, ${sa} pts) vs ${cb} (lvl ${lb}, ${sb} pts)`,
    cmpInvalid: 'Link or code rejected: ',
    leveling: 'Leveling builder', levelingNote: 'Leveling guide for the same class:',
  },
}[lang];

function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) { if (v === false || v == null) continue; if (k === 'text') el.textContent = v; else el.setAttribute(k, v === true ? '' : v); }
  for (const kid of kids.flat()) if (kid != null) el.append(kid);
  return el;
}
const nm = o => (o && (o[lang] || o.en)) || '';
const chip = (label, key, pressed, extra = {}) => h('button', {type: 'button', class: 'wk-dfilter', 'data-key': key, 'aria-pressed': String(!!pressed), text: label, ...extra});
const btn = (label, key, extra = {}) => h('button', {type: 'button', class: 'wk-tal-btn', 'data-act': key, text: label, ...extra});

async function start() {
  const rootEl = document.getElementById('wk-tal-root');
  if (!rootEl || rootEl.dataset.ready) return;
  rootEl.dataset.ready = '1';
  if (!document.querySelector('link[href*="wk-site.css"]')) document.head.append(h('link', {rel: 'stylesheet', href: new URL('wk-talents.css?v=491e32', import.meta.url).href}));  /* étape 22 */
  if (document.querySelector('link[href*="wk-site.css"]')) document.body.classList.add('wk-css-tools'); else document.head.append(h('link', {rel: 'stylesheet', href: new URL('wk-tools.css?v=491e21', import.meta.url).href}));  /* étape 22 */
  rootEl.classList.add('wk-tal'); rootEl.setAttribute('lang', lang);
  rootEl.textContent = T.loading;
  let data;
  try { data = await (await fetch(new URL('talents-data.json?v=48mm2', ROOT))).json(); } catch { rootEl.textContent = T.error; return; }
  const idx = C.buildIndex(data), cap = data.rules.level_cap.value || data.rules.points_by_level.length;
  const classList = data.classes;
  const byKey = new Map(classList.map(c => [c.key.toLowerCase(), c]));
  const state = {cls: null, level: cap, builds: new Map(), sel: null, msg: '', msgKind: 'note', shareUrl: ''};
  let store = {v: 1, cfgs: []};
  try { const s = JSON.parse(localStorage.getItem(STORE) || 'null'); if (s && s.v === 1 && Array.isArray(s.cfgs)) store = {v: 1, cfgs: s.cfgs.filter(x => x && typeof x.n === 'string' && typeof x.code === 'string' && Number.isInteger(x.l)).slice(0, MAX_CFG), cur: s.cur}; } catch { /* stockage corrompu ignoré */ }
  const persist = () => { try { localStorage.setItem(STORE, JSON.stringify({v: 1, cfgs: store.cfgs, cur: state.cls ? {code: C.encode(idx, curBuild()), l: state.level} : null})); } catch { /* ignoré */ } };
  const curBuild = () => state.builds.get(state.cls);
  const lvlOk = n => Number.isInteger(n) && n >= 1 && n <= cap;
  const say = (msg, kind = 'note') => { state.msg = msg; state.msgKind = kind; };
  const why = code => T.why[code] || code;

  // ---- état initial : lien ?b=…&l=… / ?c=… sinon dernier état local
  const q = new URLSearchParams(location.search);
  const ql = parseInt(q.get('l'), 10);
  if (lvlOk(ql)) state.level = ql;
  const adopt = (code, level, errPrefix) => {
    const r = C.decode(idx, code, level);
    if (r.build) { state.builds.set(r.build.class, r.build); state.cls = r.build.class; state.level = level; }
    if (!r.ok) say(errPrefix + why(r.reason) + (r.build ? '' : ''), 'warn');
    return r.ok;
  };
  if (q.get('b')) adopt(q.get('b'), state.level, T.badLink);
  else if (q.get('c') && byKey.get(q.get('c').toLowerCase())) { state.cls = byKey.get(q.get('c').toLowerCase()).id; state.builds.set(state.cls, C.newBuild(idx, state.cls)); }
  else if (store.cur && typeof store.cur.code === 'string' && lvlOk(store.cur.l)) { const r = C.decode(idx, store.cur.code, store.cur.l); if (r.ok) { state.builds.set(r.build.class, r.build); state.cls = r.build.class; state.level = store.cur.l; } }

  // ---- squelette
  const controls = h('div', {class: 'wk-tal-controls'}), summary = h('div', {class: 'wk-tal-card wk-tal-summary'}), live = h('p', {class: 'wk-tal-note', role: 'status', 'aria-live': 'polite'});
  const trees = h('div', {class: 'wk-tal-trees'}), panel = h('section', {class: 'wk-tal-panel', 'aria-label': T.rank}), saved = h('section', {class: 'wk-tal-card', 'aria-labelledby': 'wk-tal-saved-t'});
  const cmp = h('section', {class: 'wk-tal-card', 'aria-labelledby': 'wk-tal-cmp-t'}), reco = h('section', {class: 'wk-tal-card', 'aria-labelledby': 'wk-tal-reco-t'}, h('h3', {id: 'wk-tal-reco-t', text: T.recoTitle}), h('p', {class: 'wk-tal-note', 'data-reco': data.recommended_builds.status, text: T.recoText}));
  const cov = data.coverage;
  const ver = h('section', {class: 'wk-tal-card', 'aria-labelledby': 'wk-tal-ver-t'}, h('h3', {id: 'wk-tal-ver-t', text: T.verTitle}), h('p', {class: 'wk-tal-ver', text: T.ver(data, cov)}));
  rootEl.textContent = '';
  rootEl.append(controls, live, summary, trees, panel, saved, cmp, reco, ver);
  const cmpState = {aSrc: 'current', bSrc: 'current', aUrl: '', bUrl: '', out: null, err: ''};

  const classChips = () => h('div', {class: 'wk-dfilters'}, ...classList.map(c => chip(nm(c.name), `class:${c.id}`, state.cls === c.id, {class: 'wk-dfilter wk-tal-cls', 'data-class': c.key.toLowerCase()})));
  function renderControls() {
    controls.textContent = '';
    const exact = h('div', {class: 'wk-tal-exact'}, h('label', {for: 'wk-tal-lvl', text: T.levelExact.replace('%max%', cap)}),
      h('input', {type: 'number', inputmode: 'numeric', id: 'wk-tal-lvl', class: 'wk-tal-input', min: '1', max: String(cap), step: '1', value: String(state.level)}));
    controls.append(
      h('fieldset', {class: 'wk-tal-group'}, h('legend', {text: T.klass}), classChips()),
      h('fieldset', {class: 'wk-tal-group'}, h('legend', {text: T.level}), h('div', {class: 'wk-dfilters'}, ...LEVELS.filter(l => l <= cap).map(l => chip(String(l), `lvl:${l}`, state.level === l))), exact,
        h('p', {class: 'wk-tal-hint', text: T.levelNote.replace('%max%', cap)})));
  }

  function renderSummary() {
    summary.textContent = '';
    if (state.cls == null) { summary.append(h('p', {class: 'wk-tal-hint', text: T.pickClass})); return; }
    const b = curBuild(), v = C.validate(idx, b, state.level), total = C.pointsAtLevel(idx, state.level), left = total - v.spent;
    summary.append(h('p', {class: 'wk-tal-sumline', text: `${nm(idx.classes.get(state.cls).name)} — ${T.level} ${state.level}`}),
      h('p', {class: 'wk-tal-sumline', 'data-points-left': String(left), text: T.points(v.spent, left, total)}),
      h('progress', {class: 'wk-tal-bar', max: String(Math.max(total, 1)), value: String(Math.min(v.spent, Math.max(total, 1))), 'aria-label': T.points(v.spent, left, total)}));
    if (left < 0) summary.append(h('p', {class: 'wk-tal-warn', text: T.over}));
    const share = h('div', {class: 'wk-tal-actions'}, btn(T.share, 'share', {class: 'wk-tal-btn is-gold'}), btn(T.reset, 'reset'));
    summary.append(share);
    if (state.shareUrl) summary.append(h('p', {class: 'wk-tal-hint', text: T.linkReady}), h('input', {class: 'wk-tal-share', type: 'text', readonly: true, value: state.shareUrl, 'aria-label': T.share, 'data-share': ''}));
    summary.append(h('p', {class: 'wk-tal-hint', text: T.hint}));
  }

  function talentState(t, b) {
    const r = C.rankOf(b, t.id), a = C.allocate(idx, b, t.id, state.level);
    return {r, a, cls: ['wk-tal-node', r ? 'is-on' : '', r === t.max ? 'is-max' : '', a.ok ? 'is-open' : '', !a.ok && !r && (a.reason === 'tier' || a.reason === 'prereq') ? 'is-locked' : '', a.reason === 'no_points' ? 'is-nopts' : '',
      state.sel === t.id ? 'is-sel' : '', state.sel && idx.talents.get(state.sel).prereq?.talent === t.id ? 'is-link' : ''].filter(Boolean).join(' ')};
  }
  const talentName = t => (t.name && nm(t.name)) || T.unnamed(t.id);

  function renderTrees() {
    trees.textContent = '';
    if (state.cls == null) return;
    const b = curBuild();
    for (const tr of idx.classTrees.get(state.cls)) {
      const list = idx.byTree.get(tr.id), grid = h('div', {class: 'wk-tal-grid'});
      const at = new Map(list.map(t => [t.tier * 4 + t.col, t])), tiers = [...new Set(list.map(t => t.tier))].sort((x, y) => x - y);
      for (const tier of tiers) {
        grid.append(h('p', {class: 'wk-tal-row', text: T.row(tier + 1, tier * idx.tierPoints)}));
        for (let col = 0; col < 4; col++) {
          const t = at.get(tier * 4 + col);
          if (!t) { grid.append(h('div', {class: 'wk-tal-cell', 'aria-hidden': 'true'})); continue; }
          const s = talentState(t, b);
          grid.append(h('div', {class: 'wk-tal-cell'}, h('button', {type: 'button', class: s.cls, 'data-id': String(t.id), 'aria-label': `${talentName(t)} — ${T.rankLine(s.r, t.max)}`}, h('span', {class: 'wk-tal-nm', lang, text: talentName(t)}), h('span', {class: 'wk-tal-rk', text: `${s.r}/${t.max}`}))));
        }
      }
      trees.append(h('section', {class: 'wk-tal-tree', 'data-tree': String(tr.id), 'aria-label': nm(tr.name)},
        h('div', {class: 'wk-tal-treehead'}, h('h4', {text: nm(tr.name)}), h('small', {text: T.spent(C.spentInTree(idx, b, tr.id))}), btn('↺', 'resettree', {'data-tree': String(tr.id), 'aria-label': `${T.resetTree} — ${nm(tr.name)}`, title: T.resetTree})), grid));
    }
    trees.append(h('p', {class: 'wk-tal-hint', text: T.ruleNote}));
  }

  function renderPanel() {
    panel.textContent = '';
    if (state.cls == null || state.sel == null) { panel.hidden = state.cls == null; panel.append(h('p', {class: 'wk-tal-hint', text: T.panelEmpty})); return; }
    panel.hidden = false;
    const t = idx.talents.get(state.sel), b = curBuild(), r = C.rankOf(b, t.id), add = C.allocate(idx, b, t.id, state.level), rem = C.remove(idx, b, t.id);
    const have = C.spentInTree(idx, b, t.tree, t.tier), need = t.tier * idx.tierPoints;
    const ranks = h('ol', {class: 'wk-tal-ranks'});
    t.ranks.forEach((rk, i) => {
      const li = h('li', {class: i + 1 === r ? 'is-cur' : ''}, h('strong', {text: T.rankLine(i + 1, t.max) + ' : '}));
      const text = rk.desc && rk.desc[lang];
      li.append(text ? h('span', {text}) : (T.rankMissing ? h('span', {class: 'wk-tal-miss', text: T.rankMissing}) : h('span', {text: ''})));
      ranks.append(li);
    });
    const req = h('ul', {class: 'wk-tal-req'});
    if (t.tier > 0) req.append(h('li', {class: have < need ? 'is-bad' : '', text: T.reqTier(t.tier + 1, need, have)}));
    if (t.prereq) { const p = idx.talents.get(t.prereq.talent), pr = C.rankOf(b, p.id); req.append(h('li', {class: pr < t.prereq.rank ? 'is-bad' : '', text: T.reqPrereq(talentName(p), t.prereq.rank, p.max, pr)})); }
    if (t.requires_spell) req.append(h('li', {text: T.reqSpell(t.requires_spell)}));
    if (!req.children.length) req.append(h('li', {text: T.none}));
    const partial = t.ranks.some(rk => rk.status === 'partial');
    panel.append(...[h('h4', {text: talentName(t)}), h('p', {class: 'wk-tal-meta wk-tal-hint', text: `${nm(idx.trees.get(t.tree).name)} · ${T.pos(t.tier, t.col)}`}), ranks,
      t.ranks.some(rk => !(rk.desc && rk.desc[lang])) ? h('p', {class: 'wk-tal-hint', text: T.ranksNote}) : null, partial ? h('p', {class: 'wk-tal-hint', text: T.partial}) : null, h('h4', {text: T.reqs}), req,
      h('div', {class: 'wk-tal-ctr'}, btn('−', 'minus', {'aria-label': T.minus, disabled: r === 0}), h('output', {text: `${r}/${t.max}`, 'aria-live': 'polite'}), btn('+', 'plus', {'aria-label': T.plus, disabled: !add.ok})),
      !add.ok && r < t.max ? h('p', {class: 'wk-tal-hint', text: why(add.reason)}) : null, r > 0 && !rem.ok ? h('p', {class: 'wk-tal-hint', text: T.removeBlocked}) : null].filter(Boolean));
  }

  const cfgInfo = x => { const r = C.decode(idx, x.code, x.l); return r.build ? {cls: idx.classes.get(r.build.class), spent: C.spentTotal(idx, r.build), ok: r.ok, why: r.ok ? '' : why(r.reason)} : {cls: null, spent: 0, ok: false, why: why(r.reason)}; };
  function renderSaved() {
    saved.textContent = '';
    const input = h('input', {type: 'text', class: 'wk-tal-input wk-tal-name-in', id: 'wk-tal-cfgname', maxlength: '40', 'aria-label': T.saveName, placeholder: T.saveName});
    saved.append(h('h3', {id: 'wk-tal-saved-t', text: T.saved}), h('div', {class: 'wk-tal-actions'}, input, btn(T.save, 'save', {disabled: state.cls == null, class: 'wk-tal-btn is-gold'})));
    if (!store.cfgs.length) { saved.append(h('p', {class: 'wk-tal-hint', text: T.savedNone})); return; }
    const ul = h('ul', {class: 'wk-tal-saved'});
    store.cfgs.forEach((x, i) => {
      const info = cfgInfo(x);
      ul.append(h('li', {}, h('span', {class: 'wk-tal-sname'}, x.n, h('small', {text: info.cls ? `${nm(info.cls.name)} · ${T.level} ${x.l} · ${T.spent(info.spent)}${info.ok ? '' : ' · ' + info.why}` : info.why})),
        btn(T.load, 'load', {'data-i': String(i), disabled: !info.cls}), btn(T.del, 'del', {'data-i': String(i)})));
    });
    saved.append(ul);
  }


  function parseShare(raw) {
    const s = (raw || '').trim(); if (!s) return null;
    try { if (/[:/?]/.test(s)) { const u = new URL(s, location.href); return u.searchParams.get('b') || null; } } catch { /* pas une URL : peut-être un code */ }
    return /^\d+\.\d+\.\d+/.test(s) ? s : null;
  }
  function labelOf(src, url, build, level) {
    const cls = build && idx.classes.get(build.class), cn = cls ? nm(cls.name) : '', pts = build ? C.spentTotal(idx, build) : 0;
    if (parseShare(url)) return (cn ? cn + ' · ' : '') + T.cmpPaste;
    if (src === 'current') return T.cmpCurrent + (cn ? ' (' + cn + ', ' + T.level + ' ' + level + ')' : '');
    if (src && src.startsWith('cfg:')) { const x = store.cfgs[+src.slice(4)]; return x ? x.n : src; }
    return T.cmpSide('?');
  }
  function resolveSide(src, url) {
    const code = parseShare(url);
    if (code) { const r = C.decode(idx, code, null); const q = (() => { try { return new URL(url, location.href).searchParams.get('l'); } catch { return null; } })(); const l = Number.parseInt(q, 10); return { ...r, level: lvlOk(l) ? l : (r.build ? cap : null) }; }
    if (src === 'current') return state.cls == null ? { ok: false, reason: 'none', build: null, level: null } : { ok: true, reason: null, build: curBuild(), level: state.level };
    if (src && src.startsWith('cfg:')) { const x = store.cfgs[+src.slice(4)]; if (!x) return { ok: false, reason: 'format', build: null, level: null }; const r = C.decode(idx, x.code, null); return { ...r, level: x.l }; }
    return { ok: false, reason: 'none', build: null, level: null };
  }
  function runCompare() {
    const A = resolveSide(cmpState.aSrc, cmpState.aUrl), B = resolveSide(cmpState.bSrc, cmpState.bUrl);
    if (!A.build || !B.build) { cmpState.out = null; cmpState.err = (!A.build && A.reason && A.reason !== 'none' ? T.cmpInvalid + why(A.reason) : !B.build && B.reason && B.reason !== 'none' ? T.cmpInvalid + why(B.reason) : T.cmpNeed); return; }
    if (A.build.class !== B.build.class) { cmpState.out = null; cmpState.err = T.cmpClass; return; }
    const r = C.compare(idx, A.build, B.build);
    cmpState.err = '';
    cmpState.out = { a: A, b: B, r, aLabel: labelOf(cmpState.aSrc, cmpState.aUrl, A.build, A.level), bLabel: labelOf(cmpState.bSrc, cmpState.bUrl, B.build, B.level) };
  }
  function renderCmp() {
    const srcChips = (side, cur) => {
      const list = [chip(T.cmpCurrent, side + ':current', cur === 'current' && !parseShare(cmpState[side + 'Url']))];
      store.cfgs.forEach((x, i) => list.push(chip(x.n, side + ':cfg:' + i, cur === 'cfg:' + i && !parseShare(cmpState[side + 'Url']))));
      return h('div', {class: 'wk-dfilters'}, ...list);
    };
    const sideBox = (side, letter) => h('fieldset', {class: 'wk-tal-cmp-side', 'data-side': side}, h('legend', {text: T.cmpSide(letter)}), srcChips(side, cmpState[side + 'Src']),
      h('label', {class: 'wk-tal-hint', for: 'wk-tal-cmp-url-' + side, text: T.cmpPaste}),
      h('input', {type: 'text', class: 'wk-tal-cmp-url', id: 'wk-tal-cmp-url-' + side, 'data-side': side, 'aria-label': T.cmpPaste, value: cmpState[side + 'Url'], inputmode: 'url', autocomplete: 'off'}));
    const out = h('div', {class: 'wk-tal-cmp-out', 'data-cmp-out': ''});
    if (cmpState.err) out.append(h('p', {class: 'wk-tal-warn', 'data-cmp-err': '', text: cmpState.err}));
    else if (cmpState.out) {
      const {a, b, r, aLabel, bLabel} = cmpState.out, cls = idx.classes.get(a.build.class);
      out.append(h('p', {class: 'wk-tal-cmp-head', text: T.cmpHead(nm(cls.name), a.level ?? '—', r.spent[0], nm(cls.name), b.level ?? '—', r.spent[1])}),
        h('p', {class: 'wk-tal-hint', text: aLabel + ' · ' + bLabel}),
        h('h4', {text: T.cmpTrees}),
        h('ul', {class: 'wk-tal-cmptrees'}, ...r.trees.map(t => {
          const d = t.spent[1] - t.spent[0], delta = d === 0 ? '0' : (d > 0 ? '+' + d : String(d));
          return h('li', {'data-tree': String(t.tree)}, h('span', {class: 'wk-tal-cn', text: nm(idx.trees.get(t.tree).name)}), h('span', {class: 'wk-tal-cmp-pts', text: T.cmpPts(t.spent[0], t.spent[1])}), h('span', {class: 'wk-tal-cmp-delta' + (d > 0 ? ' is-up' : d < 0 ? ' is-down' : ''), text: delta}));
        })));
      if (!r.diff.length) out.append(h('p', {class: 'wk-tal-note', 'data-cmp-same': '', text: T.cmpSame}));
      else out.append(h('h4', {text: T.cmpDiff}), h('ul', {class: 'wk-tal-cmpdiff'}, ...r.diff.map(d => {
        const t = idx.talents.get(d.talent);
        return h('li', {'data-talent': String(d.talent)}, h('span', {class: 'wk-tal-cn', text: talentName(t)}), h('span', {class: 'wk-tal-tree-tag', text: nm(idx.trees.get(t.tree).name)}), h('span', {class: 'wk-tal-cmp-rk', text: T.cmpRank(d.a, d.b, t.max)}), h('span', {class: 'wk-tal-cmp-delta' + (d.b > d.a ? ' is-up' : ' is-down'), text: (d.b - d.a > 0 ? '+' : '') + (d.b - d.a)}));
      })));
    }
    cmp.textContent = '';
    cmp.append(h('h3', {id: 'wk-tal-cmp-t', text: T.cmpTitle}), h('p', {class: 'wk-tal-hint', text: T.cmpHint}),
      h('div', {class: 'wk-tal-cmp-sides'}, sideBox('a', 'A'), sideBox('b', 'B')),
      h('div', {class: 'wk-tal-actions'}, btn(T.cmpGo, 'compare', {class: 'wk-tal-btn is-gold'})), out);
  }

  const paint = () => { live.textContent = state.msg; live.className = state.msgKind === 'warn' ? 'wk-tal-warn' : 'wk-tal-note'; renderSummary(); renderTrees(); renderPanel(); };
  const refocus = id => { if (id != null) trees.querySelector(`.wk-tal-node[data-id="${id}"]`)?.focus({preventScroll: true}); };
  const full = () => { renderControls(); renderSaved(); renderCmp(); paint(); persist(); };


  function tap(id) {
    state.sel = id; const r = C.allocate(idx, curBuild(), id, state.level);
    if (r.ok) { state.builds.set(state.cls, r.build); say(''); } else say(why(r.reason), 'warn');
    state.shareUrl = ''; paint(); persist(); refocus(id);
  }
  function untap(id) {
    state.sel = id; const r = C.remove(idx, curBuild(), id);
    if (r.ok) { state.builds.set(state.cls, r.build); say(''); } else say(r.reason === 'no_rank' ? why('no_rank') : T.removeBlocked, 'warn');
    state.shareUrl = ''; paint(); persist(); refocus(id);
  }
  function setClass(id) {
    state.cls = id; if (!state.builds.has(id)) state.builds.set(id, C.newBuild(idx, id)); state.sel = null; say(''); state.shareUrl = ''; full();
  }
  function setLevel(n) { if (!lvlOk(n)) return; state.level = n; state.shareUrl = ''; say(''); full(); }

  // ---- événements : délégation (les nœuds sont recréés à chaque changement)
  let timer = 0, longFired = false;
  trees.addEventListener('pointerdown', e => {
    const n = e.target.closest('.wk-tal-node'); if (!n || (e.pointerType === 'mouse' && e.button !== 0)) return;
    clearTimeout(timer); longFired = false; timer = setTimeout(() => { longFired = true; untap(+n.dataset.id); navigator.vibrate?.(15); }, LONG_MS);
  });
  // le clic qui suit un appui long est ignoré (il pourrait retomber sur un nœud recréé) ; sans clic, le drapeau retombe 600 ms après le relâchement
  for (const ev of ['pointerup', 'pointercancel', 'pointerleave']) trees.addEventListener(ev, () => { clearTimeout(timer); if (longFired) setTimeout(() => { longFired = false; }, 600); });
  trees.addEventListener('contextmenu', e => { if (e.target.closest('.wk-tal-node')) e.preventDefault(); });
  trees.addEventListener('click', e => {
    const n = e.target.closest('.wk-tal-node');
    if (n) { if (longFired) { longFired = false; return; } tap(+n.dataset.id); return; }
    const b = e.target.closest('[data-act="resettree"]');
    if (b) { state.builds.set(state.cls, C.resetTree(idx, curBuild(), +b.dataset.tree)); state.sel = null; say(''); state.shareUrl = ''; paint(); persist(); }
  });
  panel.addEventListener('click', e => {
    const b = e.target.closest('[data-act]'); if (!b || state.sel == null) return;
    if (b.dataset.act === 'plus') tap(state.sel); else if (b.dataset.act === 'minus') untap(state.sel);
  });
  controls.addEventListener('click', e => {
    const b = e.target.closest('button[data-key]'); if (!b) return;
    const [k, v] = b.dataset.key.split(':');
    if (k === 'class') setClass(+v); else if (k === 'lvl') setLevel(+v);
  });
  controls.addEventListener('change', e => { if (e.target.id === 'wk-tal-lvl') { const n = parseInt(e.target.value, 10); if (lvlOk(n)) setLevel(n); else e.target.value = String(state.level); } });
  summary.addEventListener('click', async e => {
    const b = e.target.closest('[data-act]'); if (!b) return;
    if (b.dataset.act === 'reset') { state.builds.set(state.cls, C.reset(idx, curBuild())); state.sel = null; say(''); state.shareUrl = ''; paint(); persist(); }
    if (b.dataset.act === 'share') {
      state.shareUrl = `${location.origin}${location.pathname}?b=${C.encode(idx, curBuild())}&l=${state.level}`; say('');
      try { await navigator.clipboard.writeText(state.shareUrl); say(T.copied); } catch { /* copie manuelle : le lien est affiché */ }
      paint(); summary.querySelector('[data-share]')?.select?.();
    }
  });
  saved.addEventListener('click', e => {
    const b = e.target.closest('[data-act]'); if (!b) return;
    if (b.dataset.act === 'save') {
      if (state.cls == null) return;
      if (store.cfgs.length >= MAX_CFG) { say(T.saveFull, 'warn'); paint(); return; }
      const raw = saved.querySelector('#wk-tal-cfgname').value.trim().slice(0, 40);
      store.cfgs.push({n: raw || T.defName(nm(idx.classes.get(state.cls).name)), code: C.encode(idx, curBuild()), l: state.level}); say(T.savedOk); renderSaved(); renderCmp(); paint(); persist();
    } else if (b.dataset.act === 'del') { store.cfgs.splice(+b.dataset.i, 1); say(T.deleted); renderSaved(); renderCmp(); paint(); persist(); }
    else if (b.dataset.act === 'load') {
      const x = store.cfgs[+b.dataset.i]; if (!x) return;
      const r = C.decode(idx, x.code, x.l);
      if (r.build) { state.builds.set(r.build.class, r.build); state.cls = r.build.class; state.level = x.l; state.sel = null; state.shareUrl = ''; say(r.ok ? T.loaded : T.badSaved + why(r.reason), r.ok ? 'note' : 'warn'); full(); }
      else { say(T.badSaved + why(r.reason), 'warn'); paint(); }
    }
  });

  cmp.addEventListener('click', e => {
    const b = e.target.closest('button[data-key], button[data-act]'); if (!b) return;
    if (b.dataset.act === 'compare') { runCompare(); renderCmp(); return; }
    const key = b.dataset.key || '';
    const m = key.match(/^(a|b):(current|cfg:\d+)$/); if (!m) return;
    cmpState[m[1] + 'Src'] = m[2]; cmpState[m[1] + 'Url'] = ''; renderCmp();
  });
  cmp.addEventListener('input', e => {
    const inp = e.target.closest('.wk-tal-cmp-url'); if (!inp) return;
    cmpState[inp.dataset.side + 'Url'] = inp.value;
  });

  // lien vers le générateur de leveling (même classe)
  const lvlLink = h('p', {class: 'wk-tal-links'}, h('span', {class: 'wk-tal-hint', text: T.levelingNote}), h('a', {class: 'wk-tal-link', 'data-wk-lvl-link': '', href: new URL(`${lang === 'en' ? 'en/guides/leveling-builder' : 'fr/guides/generateur-de-leveling'}/`, ROOT).href, text: T.leveling}));
  ver.append(lvlLink);

  full();
}

if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
