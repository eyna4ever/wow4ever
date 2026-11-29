// V47 MM2 — générateur de guides de leveling (page « Générateur de leveling »). Vanilla, sans dépendance, sans réseau hors lecture de leveling-data.json (même origine).
// Choix prédéfinis et cliquables ; guide produit par leveling-core.mjs (déterministe, sans IA) ; suivi de progression en localStorage seulement.
// Rien n'est inventé : « non indiqué » là où aucune source n'existe ; les quêtes viennent d'une base tierce et restent « à confirmer ».
import {options, validateProfile, recommend, name} from './leveling-core.mjs?v=47mm2';

const ROOT = new URL('./', import.meta.url);
const STORE = 'wk-lvl-v1';
const lang = document.documentElement.lang === 'en' ? 'en' : 'fr';
const FROM_PRESETS = [1, 10, 20, 30, 40, 50, 59], TO_PRESETS = [10, 20, 30, 40, 50, 60], QUEST_STEP = 40;
const T = {
  fr: {
    loading: 'Chargement des données du guide…', error: 'Données indisponibles.', needs: 'Pour générer ton guide, choisis :',
    faction: 'Faction', race: 'Race', cls: 'Classe', spec: 'Voie de talents (facultatif)', noSpec: 'Aucune voie', pickClass: 'Choisis d’abord une classe.',
    from: 'Niveau actuel', to: 'Niveau souhaité', exact: 'Niveau précis (1 à 60)', prim: 'Métiers principaux', sec: 'Métiers secondaires', orient: 'Orientation', mode: 'Progression',
    pve: 'PvE', pvp: 'PvP', solo: 'Solo', group: 'En groupe', resetProfile: 'Réinitialiser mes choix', resetProgress: 'Effacer mon suivi',
    summary: 'Ton parcours', levels: (a, b) => `niveaux ${a} → ${b}`, stageLevels: (a, b) => (a === b ? `Niveau ${a}` : `Niveaux ${a}–${b}`),
    zone: 'Parcours par zones', official: (a, b) => `Fourchette officielle : ${a}–${b}`, toConfirm: 'Quêtes : à confirmer', notGiven: 'Non indiqué', noZone: 'Aucune zone avec des quêtes connues pour ces niveaux : non indiqué.',
    fitting: n => `${n} quête${n > 1 ? 's' : ''} adaptée${n > 1 ? 's' : ''}`, xp: n => `${n.toLocaleString('fr-FR')} XP au total`, showQuests: 'Voir les quêtes', more: 'Afficher plus de quêtes',
    questMeta: (l, m, xp) => `niv. ${l}${m > 0 ? ` (min. ${m})` : ''}${xp == null ? '' : ` · ${xp} XP`}`, stageDone: 'Étape terminée', questsEn: 'Titres des quêtes en anglais (non traduits dans les données).',
    done: (a, b) => `${a} / ${b} faites`, progress: 'Suivi de progression', progressNote: 'Coché = fait. Enregistré uniquement dans ce navigateur (aucun compte, aucun envoi).',
    dungeons: 'Donjons (5 joueurs)', dungeonsSolo: 'Les donjons sont des instances de 5 joueurs : choisis « En groupe » pour les afficher.', dungeonsNone: 'Aucun donjon avec niveaux publiés ne correspond à ces niveaux.',
    dOfficial: 'Officiel', dConfirm: 'À confirmer', dBosses: 'niveaux des boss', dNoLevel: 'Niveau non indiqué (jamais proposés) : ',
    profs: 'Métiers choisis', recipes: 'Recettes et composants', calc: 'Calculateur de composants', kinds: {'primary-crafting': 'principal (fabrication)', 'primary-gathering': 'principal (récolte)', secondary: 'secondaire'},
    talentLink: 'Simulateur de talents', talentFor: c => `Simule les talents de ta classe (${c}).`,
    spec2: 'Voie choisie', pvpRel: 'Pages JcJ du wiki', notGivenTitle: 'Non indiqué dans les données', notes: 'Remarques',
    thirdParty: 'Les quêtes viennent d’une base de données tierce : elles restent « à confirmer ». Classes par race, voies de talents, niveaux des 9 nouveaux donjons : sources officielles Blizzard.',
    rule: 'Règle du guide (déterministe, sans IA) : à chaque niveau, la zone qui a le plus de quêtes adaptées à ta faction ; une quête convient si son niveau minimal est atteint et si son niveau est à 3 niveaux ou moins du tien.',
    yes: 'oui',
  },
  en: {
    loading: 'Loading guide data…', error: 'Data unavailable.', needs: 'To generate your guide, choose:',
    faction: 'Faction', race: 'Race', cls: 'Class', spec: 'Talent path (optional)', noSpec: 'No path', pickClass: 'Choose a class first.',
    from: 'Current level', to: 'Target level', exact: 'Exact level (1 to 60)', prim: 'Primary professions', sec: 'Secondary professions', orient: 'Focus', mode: 'Play style',
    pve: 'PvE', pvp: 'PvP', solo: 'Solo', group: 'In a group', resetProfile: 'Reset my choices', resetProgress: 'Clear my tracking',
    summary: 'Your route', levels: (a, b) => `levels ${a} → ${b}`, stageLevels: (a, b) => (a === b ? `Level ${a}` : `Levels ${a}–${b}`),
    zone: 'Route by zone', official: (a, b) => `Official range: ${a}–${b}`, toConfirm: 'Quests: to be confirmed', notGiven: 'Not given', noZone: 'No zone with known quests for these levels: not given.',
    fitting: n => `${n} fitting quest${n > 1 ? 's' : ''}`, xp: n => `${n.toLocaleString('en-US')} XP in total`, showQuests: 'Show quests', more: 'Show more quests',
    questMeta: (l, m, xp) => `lvl ${l}${m > 0 ? ` (min. ${m})` : ''}${xp == null ? '' : ` · ${xp} XP`}`, stageDone: 'Stage completed', questsEn: 'Quest titles are in English (not translated in the data).',
    done: (a, b) => `${a} / ${b} done`, progress: 'Progress tracking', progressNote: 'Ticked = done. Saved only in this browser (no account, nothing sent).',
    dungeons: 'Dungeons (5-player)', dungeonsSolo: 'Dungeons are 5-player instances: choose “In a group” to show them.', dungeonsNone: 'No dungeon with published levels matches these levels.',
    dOfficial: 'Official', dConfirm: 'To be confirmed', dBosses: 'boss levels', dNoLevel: 'Level not given (never suggested): ',
    profs: 'Chosen professions', recipes: 'Recipes and components', calc: 'Component calculator', kinds: {'primary-crafting': 'primary (crafting)', 'primary-gathering': 'primary (gathering)', secondary: 'secondary'},
    talentLink: 'Talent builder', talentFor: c => `Try the talents of your class (${c}).`,
    spec2: 'Chosen path', pvpRel: 'PvP pages of the wiki', notGivenTitle: 'Not given in the data', notes: 'Notes',
    thirdParty: 'Quests come from a third-party database: they stay “to be confirmed”. Classes per race, talent paths and the levels of the 9 new dungeons: official Blizzard sources.',
    rule: 'Guide rule (deterministic, no AI): at each level, the zone with the most quests fitting your faction; a quest fits if its minimum level is reached and its level is within 3 levels of yours.',
    yes: 'yes',
  },
}[lang];

function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) { if (v === false || v == null) continue; if (k === 'text') el.textContent = v; else el.setAttribute(k, v === true ? '' : v); }
  for (const kid of kids.flat()) if (kid != null) el.append(kid);
  return el;
}
const chip = (label, key, pressed, extra = {}) => h('button', {type: 'button', class: 'wk-dfilter', 'data-key': key, 'aria-pressed': String(!!pressed), text: label, ...extra});
const href = path => new URL(path, ROOT).href;

async function start() {
  const rootEl = document.getElementById('wk-lvl-root');
  if (!rootEl || rootEl.dataset.ready) return;
  rootEl.dataset.ready = '1';
  rootEl.append(h('p', {class: 'wk-lvl-note', text: T.loading}));
  document.head.append(h('link', {rel: 'stylesheet', href: new URL('wk-leveling.css?v=47mm2', import.meta.url).href}));
  let data;
  try { data = await (await fetch(new URL('leveling-data.json?v=47mm2', import.meta.url))).json(); } catch { rootEl.textContent = T.error; return; }
  if (data.v !== 1) { rootEl.textContent = T.error; return; }

  const blank = {faction: null, race: null, class: null, spec: null, from: null, to: null, professions: [], orientation: 'pve', mode: 'solo'};
  const state = {p: {...blank}, done: {q: new Set(), d: new Set(), s: new Set()}, shown: new Map()};
  try {
    const saved = JSON.parse(localStorage.getItem(STORE) || 'null');
    if (saved && saved.v === 1) {
      const ids = (list, max) => new Set((Array.isArray(list) ? list : []).filter(x => typeof x === 'string' || Number.isInteger(x)).slice(0, max));
      state.done = {q: ids(saved.done?.q, 6000), d: ids(saved.done?.d, 100), s: ids(saved.done?.s, 600)};
      const p = saved.p ?? {};
      // un profil enregistré qui n'est plus valide pour les données actuelles est simplement ignoré, champ par champ
      state.p = {...blank, faction: p.faction ?? null, race: p.race ?? null, class: p.class ?? null, spec: p.spec ?? null, from: p.from ?? null, to: p.to ?? null,
        professions: Array.isArray(p.professions) ? p.professions : [], orientation: p.orientation === 'pvp' ? 'pvp' : 'pve', mode: p.mode === 'group' ? 'group' : 'solo'};
      sanitize();
    }
  } catch { /* stockage indisponible */ }
  function sanitize() {
    const p = state.p, race = data.races.find(r => r.id === p.race), cls = data.classes.find(c => c.id === p.class);
    if (!data.factions.some(f => f.id === p.faction)) p.faction = null;
    if (!race || (p.faction && race.faction !== p.faction)) p.race = null; else p.faction = race.faction;
    if (!cls || (race && !race.classes.includes(cls.id))) { p.class = null; p.spec = null; }
    if (p.spec && !(cls?.specs ?? []).some(s => s.id === p.spec)) p.spec = null;
    const known = new Set(data.professions.map(x => x.id));
    p.professions = [...new Set(p.professions.filter(id => known.has(id)))];
    for (const key of ['from', 'to']) { const n = Number(p[key]); p[key] = Number.isInteger(n) && n >= 1 && n <= data.maxLevel ? n : null; }
    if (p.from != null && p.to != null && p.to <= p.from) p.to = null;
  }
  const save = () => {
    try { localStorage.setItem(STORE, JSON.stringify({v: 1, p: state.p, done: {q: [...state.done.q], d: [...state.done.d], s: [...state.done.s]}})); } catch { /* ignoré */ }
  };

  const controls = h('div', {class: 'wk-lvl-controls'}), guide = h('div', {class: 'wk-lvl-guide', 'aria-live': 'polite'});
  rootEl.textContent = '';
  rootEl.append(controls, guide);
  const group = (legend, ...kids) => h('fieldset', {class: 'wk-lvl-group'}, h('legend', {text: legend}), ...kids);
  const chips = (...list) => h('div', {class: 'wk-dfilters'}, ...list);

  function renderControls() {
    const p = state.p, opt = options(data, {faction: p.faction, race: p.race, class: p.class});
    const races = opt.races.filter(r => !p.class || r.classes.includes(p.class));
    const profChips = kind => chips(...data.professions.filter(x => (kind === 'primary') === x.kind.startsWith('primary')).map(x => chip(name(x, lang), `prof:${x.id}`, p.professions.includes(x.id))));
    const levelNum = (id, key, label) => h('div', {class: 'wk-lvl-exact'}, h('label', {for: id, text: label}),
      h('input', {type: 'number', inputmode: 'numeric', id, class: 'wk-lvl-input', min: '1', max: String(data.maxLevel), step: '1', value: p[key] ?? ''}));
    controls.textContent = '';
    controls.append(
      group(T.faction, chips(...data.factions.map(f => chip(name(f, lang), `faction:${f.id}`, p.faction === f.id)))),
      group(T.race, chips(...races.map(r => chip(name(r, lang), `race:${r.id}`, p.race === r.id)))),
      group(T.cls, chips(...opt.classes.map(c => chip(name(c, lang), `class:${c.id}`, p.class === c.id)))),
      group(T.spec, p.class ? chips(chip(T.noSpec, 'spec:', !p.spec), ...opt.specs.map(s => chip(name(s, lang), `spec:${s.id}`, p.spec === s.id))) : h('p', {class: 'wk-lvl-hint', text: T.pickClass})),
      group(T.from, chips(...FROM_PRESETS.map(n => chip(String(n), `from:${n}`, p.from === n))), levelNum('wk-lvl-from', 'from', T.exact)),
      group(T.to, chips(...TO_PRESETS.map(n => chip(String(n), `to:${n}`, p.to === n, p.from != null && n <= p.from ? {disabled: true} : {}))), levelNum('wk-lvl-to', 'to', T.exact)),
      group(T.prim, profChips('primary')), group(T.sec, profChips('secondary')),
      group(T.orient, chips(chip(T.pve, 'orient:pve', p.orientation === 'pve'), chip(T.pvp, 'orient:pvp', p.orientation === 'pvp'))),
      group(T.mode, chips(chip(T.solo, 'mode:solo', p.mode === 'solo'), chip(T.group, 'mode:group', p.mode === 'group'))),
      h('div', {class: 'wk-lvl-tools'}, h('button', {type: 'button', class: 'wk-dfilter', 'data-key': 'reset:profile', text: T.resetProfile})));
  }

  const msg = code => (data.messages[code] ?? {})[lang === 'en' ? 'e' : 'f'] ?? code;
  const gapLine = (key, gap) => h('li', {class: `wk-lvl-gap is-${gap.status}`, 'data-gap': key}, h('strong', {text: gap.status === 'non-indique' ? `${T.notGiven} — ` : ''}), document.createTextNode(lang === 'en' ? gap.e : gap.f));
  const questItem = q => {
    const [id, title, min, lvl, , xp] = q, boxId = `wk-q-${id}`;
    return h('li', {class: 'wk-lvl-quest'}, h('label', {class: 'wk-lvl-check', for: boxId}, h('input', {type: 'checkbox', id: boxId, 'data-q': String(id), checked: state.done.q.has(id)}),
      h('span', {}, h('span', {class: 'wk-lvl-qtitle', text: title, lang: 'en'}), h('small', {class: 'wk-lvl-qmeta', text: T.questMeta(lvl, min, xp)}))));
  };
  const renderQuests = (list, quests, key) => {
    const n = state.shown.get(key) ?? QUEST_STEP, slice = quests.slice(0, n);
    list.textContent = '';
    list.append(...slice.map(questItem));
    if (quests.length > n) list.append(h('li', {}, h('button', {type: 'button', class: 'wk-dfilter wk-lvl-more', 'data-more': key, text: `${T.more} (${quests.length - n})`})));
  };

  let current = null;   // dernier guide affiché : {rec, quests: Map(stageKey -> [])}
  function renderGuide() {
    guide.textContent = '';
    const check = validateProfile(data, state.p);
    const missing = check.errors.filter(e => ['faction', 'race', 'class', 'level-from', 'level-to'].includes(e) && (state.p[{faction: 'faction', race: 'race', class: 'class', 'level-from': 'from', 'level-to': 'to'}[e]] == null));
    if (!check.ok) {
      current = null;
      const items = (missing.length ? missing : check.errors).map(code => h('li', {text: msg(code)}));
      guide.append(h('section', {class: 'wk-lvl-card wk-lvl-wait'}, h('p', {class: 'wk-lvl-hint', text: T.needs}), h('ul', {class: 'wk-lvl-list'}, ...items)));
      return;
    }
    const rec = recommend(data, state.p), p = rec.profile;
    const cls = data.classes.find(c => c.id === p.class), race = data.races.find(r => r.id === p.race), faction = data.factions.find(f => f.id === p.faction);
    const quests = new Map();
    const head = h('section', {class: 'wk-lvl-card wk-lvl-head', 'aria-labelledby': 'wk-lvl-sum'}, h('h3', {id: 'wk-lvl-sum', text: T.summary}),
      h('p', {class: 'wk-lvl-sumline', text: [name(faction, lang), name(race, lang), name(cls, lang) + (rec.spec ? ` (${name(rec.spec, lang)})` : ''), T.levels(p.from, p.to), p.orientation === 'pvp' ? T.pvp : T.pve, p.mode === 'group' ? T.group : T.solo].join(' · ')}),
      h('p', {class: 'wk-lvl-total', 'aria-live': 'polite'}), h('progress', {class: 'wk-lvl-bar', max: '1', value: '0', 'aria-label': T.progress}),
      h('p', {class: 'wk-lvl-note', text: T.progressNote}), h('p', {class: 'wk-lvl-note', text: T.rule}), h('p', {class: 'wk-lvl-note', text: T.thirdParty}),
      ...rec.notes.map(code => h('p', {class: 'wk-lvl-note wk-lvl-remark', text: msg(code)})),
      h('div', {class: 'wk-lvl-tools'}, h('button', {type: 'button', class: 'wk-dfilter', 'data-key': 'reset:progress', text: T.resetProgress})));
    guide.append(head);

    // parcours de zones
    const route = h('section', {class: 'wk-lvl-card', 'aria-labelledby': 'wk-lvl-route'}, h('h3', {id: 'wk-lvl-route', text: T.zone}), h('p', {class: 'wk-lvl-note', text: T.questsEn}));
    rec.stages.forEach((s, i) => {
      const key = `${s.zoneId ?? 'none'}@${s.from}`, card = h('article', {class: 'wk-lvl-stage', 'data-stage': key});
      const title = h('h4', {}, h('span', {class: 'wk-lvl-lv', text: T.stageLevels(s.from, s.to)}), ' — ');
      if (s.zone) title.append(h('a', {href: href(s.zone.u[lang === 'en' ? 'en' : 'fr']), text: name(s.zone, lang)})); else title.append(document.createTextNode(T.notGiven));
      card.append(title);
      if (!s.zone) { card.append(h('p', {class: 'wk-lvl-hint', text: T.noZone})); route.append(card); return; }
      const tags = h('div', {class: 'wk-lvl-tags'}, h('span', {class: 'v41-tag', text: T.toConfirm}));
      if (s.zone.official) tags.append(h('span', {class: 'v41-tag', text: T.official(...s.zone.official)}));
      card.append(tags, h('p', {class: 'wk-lvl-meta', text: [T.fitting(s.quests.length), s.xp == null ? null : T.xp(s.xp)].filter(Boolean).join(' · ')}));
      if (s.quests.length) {
        const details = h('details', {class: 'wk-lvl-details', 'data-stage': key}, h('summary', {}, h('span', {text: T.showQuests}), ' ', h('span', {class: 'wk-lvl-count', 'data-count': key})), h('ul', {class: 'wk-lvl-qlist'}));
        quests.set(key, s.quests); card.append(details);
      }
      card.append(h('label', {class: 'wk-lvl-check wk-lvl-stagecheck', for: `wk-s-${i}`}, h('input', {type: 'checkbox', id: `wk-s-${i}`, 'data-s': key, checked: state.done.s.has(key)}), h('span', {text: T.stageDone})));
      route.append(card);
    });
    guide.append(route);

    // donjons
    const dun = h('section', {class: 'wk-lvl-card', 'aria-labelledby': 'wk-lvl-dun'}, h('h3', {id: 'wk-lvl-dun', text: T.dungeons}));
    if (p.mode !== 'group') dun.append(h('p', {class: 'wk-lvl-hint', text: T.dungeonsSolo}));
    else {
      if (!rec.dungeons.length) dun.append(h('p', {class: 'wk-lvl-hint', text: T.dungeonsNone}));
      const ul = h('ul', {class: 'wk-lvl-list wk-lvl-dungeons'});
      for (const d of rec.dungeons) {
        const boxId = `wk-d-${d.id}`;
        ul.append(h('li', {class: 'wk-lvl-dungeon'}, h('label', {class: 'wk-lvl-check', for: boxId}, h('input', {type: 'checkbox', id: boxId, 'data-d': d.id, checked: state.done.d.has(d.id)}),
          h('span', {}, h('a', {href: href(d.u[lang === 'en' ? 'en' : 'fr']), text: name(d, lang)}), h('small', {class: 'wk-lvl-qmeta', text: ` ${d.levels[0] === d.levels[1] ? d.levels[0] : `${d.levels[0]}–${d.levels[1]}`} · ${d.status === 'official' ? T.dOfficial : T.dConfirm}${d.basis === 'bosses' ? ` · ${T.dBosses}` : ''}`})))));
      }
      dun.append(ul);
      const nolv = data.dungeons.filter(d => !d.levels).map(d => name(d, lang));
      if (nolv.length) dun.append(h('p', {class: 'wk-lvl-note', text: T.dNoLevel + nolv.join(', ')}));
    }
    guide.append(dun);

    // métiers : liens vers les recettes et le calculateur V46
    if (rec.professions.length) {
      const profs = h('section', {class: 'wk-lvl-card', 'aria-labelledby': 'wk-lvl-prof'}, h('h3', {id: 'wk-lvl-prof', text: T.profs}));
      const ul = h('ul', {class: 'wk-lvl-list'});
      for (const x of rec.professions) {
        const u = x.u[lang === 'en' ? 'en' : 'fr'];
        ul.append(h('li', {class: 'wk-lvl-prof'}, h('strong', {text: name(x, lang)}), h('small', {class: 'wk-lvl-qmeta', text: ` ${T.kinds[x.kind]}`}),
          h('span', {class: 'wk-lvl-links'}, h('a', {class: 'wk-lvl-link', href: href(u), text: T.recipes}), h('a', {class: 'wk-lvl-link', href: href(`${u}#calculateur`), text: T.calc}))));
      }
      profs.append(ul, h('ul', {class: 'wk-lvl-list'}, gapLine('components', rec.gaps.components)));
      guide.append(profs);
    }
    if (rec.pvp.length) guide.append(h('section', {class: 'wk-lvl-card'}, h('h3', {text: T.pvpRel}), h('ul', {class: 'wk-lvl-list'}, ...rec.pvp.map(x => h('li', {}, h('a', {class: 'wk-lvl-link', href: href(x.u[lang === 'en' ? 'en' : 'fr']), text: name(x, lang)}))))));
    if (rec.spec) guide.append(h('section', {class: 'wk-lvl-card'}, h('h3', {text: T.spec2}), h('p', {class: 'wk-lvl-sumline', text: `${name(cls, lang)} — ${name(rec.spec, lang)}`})));

    // V48 : lien vers le simulateur de talents pour la classe choisie (aucune donnée ajoutée ici)
    if (cls) guide.append(h('section', {class: 'wk-lvl-card'}, h('h3', {text: T.talentLink}), h('p', {class: 'wk-lvl-meta', text: T.talentFor(name(cls, lang))}),
      h('a', {class: 'wk-lvl-tlink', 'data-wk-tal-link': cls.id, href: href(`${lang === 'en' ? 'en/guides/talent-builder' : 'fr/guides/simulateur-de-talents'}/?c=${encodeURIComponent(cls.id)}`), text: T.talentLink})));

    // ce que le guide ne peut pas dire
    const gaps = Object.entries(rec.gaps).filter(([k, g]) => g.status === 'non-indique');
    guide.append(h('section', {class: 'wk-lvl-card', 'aria-labelledby': 'wk-lvl-gaps'}, h('h3', {id: 'wk-lvl-gaps', text: T.notGivenTitle}), h('ul', {class: 'wk-lvl-list'}, ...gaps.map(([k, g]) => gapLine(k, g)))));
    current = {rec, quests};
    for (const [key, list] of quests) {
      const d = guide.querySelector(`details[data-stage="${CSS.escape(key)}"]`);
      d.addEventListener('toggle', () => { if (d.open && !d.dataset.filled) { d.dataset.filled = '1'; renderQuests(d.querySelector('ul'), list, key); } });
    }
    updateProgress();
  }

  function updateProgress() {
    if (!current) return;
    let total = 0, done = 0;
    for (const [key, list] of current.quests) {
      const n = list.reduce((a, q) => a + (state.done.q.has(q[0]) ? 1 : 0), 0);
      total += list.length; done += n;
      const el = guide.querySelector(`[data-count="${CSS.escape(key)}"]`); if (el) el.textContent = `(${T.done(n, list.length)})`;
    }
    const dungeons = current.rec.dungeons, dd = dungeons.reduce((a, d) => a + (state.done.d.has(d.id) ? 1 : 0), 0);
    total += dungeons.length; done += dd;
    const bar = guide.querySelector('.wk-lvl-bar'), line = guide.querySelector('.wk-lvl-total');
    if (bar) bar.value = total ? done / total : 0;
    if (line) line.textContent = T.done(done, total);
  }

  const apply = () => { sanitize(); save(); renderControls(); renderGuide(); };
  rootEl.addEventListener('click', e => {
    const more = e.target.closest('button[data-more]');
    if (more) { const key = more.dataset.more, list = current?.quests.get(key); if (list) { state.shown.set(key, (state.shown.get(key) ?? QUEST_STEP) + QUEST_STEP); renderQuests(more.closest('ul'), list, key); } return; }
    const b = e.target.closest('button[data-key]');
    if (!b || b.disabled) return;
    const [kind, ...rest] = b.dataset.key.split(':'), value = rest.join(':'), p = state.p;
    if (kind === 'faction') { p.faction = value; if (p.race && data.races.find(r => r.id === p.race)?.faction !== value) p.race = null; }
    else if (kind === 'race') { p.race = value; p.faction = data.races.find(r => r.id === value).faction; }
    else if (kind === 'class') { p.class = value; p.spec = null; }
    else if (kind === 'spec') p.spec = value || null;
    else if (kind === 'from') { p.from = Number(value); if (p.to != null && p.to <= p.from) p.to = null; }
    else if (kind === 'to') p.to = Number(value);
    else if (kind === 'prof') p.professions = p.professions.includes(value) ? p.professions.filter(x => x !== value) : [...p.professions, value];
    else if (kind === 'orient') p.orientation = value;
    else if (kind === 'mode') p.mode = value;
    else if (kind === 'reset' && value === 'profile') Object.assign(p, {...blank, professions: []});
    else if (kind === 'reset' && value === 'progress') { state.done = {q: new Set(), d: new Set(), s: new Set()}; state.shown.clear(); save(); renderGuide(); return; }
    apply();
    const again = controls.querySelector(`[data-key="${CSS.escape(b.dataset.key)}"]`); if (again && !again.disabled) again.focus({preventScroll: true});
  });
  rootEl.addEventListener('change', e => {
    const t = e.target;
    if (t.matches('.wk-lvl-input')) {
      const key = t.id === 'wk-lvl-from' ? 'from' : 'to', n = Number(t.value);
      state.p[key] = t.value.trim() !== '' && Number.isInteger(n) ? n : null;
      if (key === 'from' && state.p.to != null && state.p.to <= state.p.from) state.p.to = null;
      save(); sanitize(); renderControls(); renderGuide(); controls.querySelector(`#${t.id}`)?.focus({preventScroll: true}); return;
    }
    const set = t.dataset.q != null ? state.done.q : t.dataset.d != null ? state.done.d : t.dataset.s != null ? state.done.s : null;
    if (!set) return;
    const val = t.dataset.q != null ? Number(t.dataset.q) : t.dataset.d ?? t.dataset.s;
    if (t.checked) set.add(val); else set.delete(val);
    save(); updateProgress();
  });
  renderControls(); renderGuide();
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
