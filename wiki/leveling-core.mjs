// V47 MM1 — cœur du générateur de guides de leveling. Fonctions pures, sans DOM, sans réseau, sans hasard : mêmes choix => même guide.
// Données : leveling-data.json (dérivé de pipeline/data/leveling/leveling-v47.json par outils/v47/build_leveling.py).
// Rien n'est deviné : une section sans source reste « non indiqué » (data.gaps). Le profil est un objet JSON simple (v:1) :
// une future synchronisation avec l'armurerie pourra le remplir sans que la page en dépende.

export const PROFILE_VERSION = 1;
const ORIENTATIONS = ['pve', 'pvp'], MODES = ['solo', 'group'];
const SIDE = {alliance: 'a', horde: 'h'};

const asInt = v => (typeof v === 'number' || (typeof v === 'string' && v.trim() !== '')) && Number.isInteger(Number(v)) ? Number(v) : null;
const byId = (list, id) => list.find(item => item.id === id) ?? null;
export const name = (item, lang) => (lang === 'en' ? item.e : item.f);

/** Choix proposés à chaque étape (boutons cliquables). Chaque liste dépend des choix précédents : faction -> race -> classe -> voie. */
export function options(data, sel = {}) {
  const race = byId(data.races, sel.race), cls = byId(data.classes, sel.class);
  const races = data.races.filter(r => !sel.faction || r.faction === sel.faction);
  const classes = data.classes.filter(c => (race ? race.classes.includes(c.id) : sel.faction ? data.races.some(r => r.faction === sel.faction && r.classes.includes(c.id)) : true));
  return {
    factions: data.factions, races, classes,
    specs: cls ? cls.specs : [],
    professions: data.professions,
    levels: {min: 1, max: data.maxLevel},
    orientations: ORIENTATIONS, modes: MODES,
  };
}

/** Valide et normalise un profil. Retourne {ok, errors:[codes], profile}. Aucune valeur par défaut inventée pour la faction, la race, la classe ni les niveaux. */
export function validateProfile(data, input = {}) {
  const errors = [], p = {v: PROFILE_VERSION};
  const faction = byId(data.factions, input.faction), race = byId(data.races, input.race), cls = byId(data.classes, input.class);
  if (!faction) errors.push('faction'); else p.faction = faction.id;
  if (!race) errors.push('race'); else { p.race = race.id; if (faction && race.faction !== faction.id) errors.push('race-faction'); }
  if (!cls) errors.push('class'); else { p.class = cls.id; if (race && !race.classes.includes(cls.id)) errors.push('class-race'); }
  if (input.spec == null || input.spec === '') p.spec = null;
  else if (!cls || !cls.specs.some(s => s.id === input.spec)) errors.push('spec');
  else p.spec = input.spec;
  const from = asInt(input.from), to = asInt(input.to);
  if (from == null || from < 1 || from > data.maxLevel) errors.push('level-from'); else p.from = from;
  if (to == null || to < 1 || to > data.maxLevel) errors.push('level-to'); else p.to = to;
  if (p.from != null && p.to != null && p.to <= p.from) errors.push('level-order');
  const profs = Array.isArray(input.professions) ? input.professions : [];
  const known = new Set(data.professions.map(x => x.id));
  if (profs.some(id => !known.has(id))) errors.push('profession');
  p.professions = [...new Set(profs.filter(id => known.has(id)))].sort();
  const orientation = input.orientation ?? 'pve', mode = input.mode ?? 'solo';
  if (!ORIENTATIONS.includes(orientation)) errors.push('orientation'); else p.orientation = orientation;
  if (!MODES.includes(mode)) errors.push('mode'); else p.mode = mode;
  return {ok: errors.length === 0, errors, profile: p};
}

/** Une quête convient au niveau L (règle du moteur, pas une donnée du jeu) : niveau minimal atteint et niveau de la quête à moins de `window` niveaux de L. */
export function questFits(data, quest, level, side) {
  const [, , min, lvl, qs] = quest;
  return (qs === 'b' || qs === side) && min <= level && level >= lvl - data.window.below && level <= lvl + data.window.above;
}

function zoneScores(data, side, level) {
  return data.zones.filter(z => !z.capital).map(z => ({zone: z, score: z.quests.reduce((n, q) => n + (questFits(data, q, level, side) ? 1 : 0), 0)}));
}

/**
 * Parcours de zones : pour chaque niveau L de `from` à `to - 1`, la zone avec le plus de quêtes adaptées au camp ; à égalité, celle dont la
 * fourchette officielle contient L, puis l'identifiant. On reste dans la zone précédente tant qu'elle garde au moins 70 % du meilleur score.
 * Aucune zone avec quêtes : on retient la zone dont la fourchette officielle contient L (quêtes « non indiquées »), sinon aucune (zone null).
 */
export function planStages(data, profile) {
  const side = SIDE[profile.faction], perLevel = [], start = byId(data.races, profile.race)?.start ?? null;
  let previous = null;
  for (let level = profile.from; level < profile.to; level++) {
    const scored = zoneScores(data, side, level);
    if (start && level >= start.levels[0] && level <= start.levels[1]) {   // départ officiel de la race (Skyborne : île de Zéphras, niveaux 1–12)
      const entry = scored.find(s => s.zone.id === start.zone);
      previous = start.zone; perLevel.push({level, zone: entry.zone, score: entry.score}); continue;
    }
    const inRange = z => z.official != null && level >= z.official[0] && level <= z.official[1];
    scored.sort((a, b) => b.score - a.score || inRange(b.zone) - inRange(a.zone) || (a.zone.id < b.zone.id ? -1 : 1));
    let pick = scored[0].score > 0 ? scored[0] : null;
    if (pick && previous) {
      const prev = scored.find(s => s.zone.id === previous);
      if (prev && prev.score > 0 && prev.score * 10 >= pick.score * 7) pick = prev;
    }
    if (!pick) { const z = data.zones.filter(inRange).sort((a, b) => (a.id < b.id ? -1 : 1))[0]; pick = z ? {zone: z, score: 0} : null; }
    previous = pick ? pick.zone.id : null;
    perLevel.push({level, zone: pick ? pick.zone : null, score: pick ? pick.score : 0});
  }
  const stages = [];
  for (const item of perLevel) {
    const last = stages[stages.length - 1];
    if (last && (last.zone ? last.zone.id : null) === (item.zone ? item.zone.id : null)) { last.to = item.level; continue; }
    stages.push({zone: item.zone, from: item.level, to: item.level});
  }
  return stages.map(stage => {
    if (!stage.zone) return {zoneId: null, from: stage.from, to: stage.to, quests: [], xp: null};
    const seen = new Set(), quests = [];
    for (let level = stage.from; level <= stage.to; level++) {
      for (const q of stage.zone.quests) if (!seen.has(q[0]) && questFits(data, q, level, side)) { seen.add(q[0]); quests.push(q); }
    }
    quests.sort((a, b) => a[3] - b[3] || a[2] - b[2] || a[0] - b[0]);
    const xps = quests.map(q => q[5]).filter(x => x != null);
    return {zoneId: stage.zone.id, from: stage.from, to: stage.to, quests, xp: xps.length ? xps.reduce((a, b) => a + b, 0) : null};
  });
}

/** Donjons de 5 joueurs dont les niveaux recoupent [from, to] : seulement en groupe ; sans niveau publié, jamais proposés. */
export function planDungeons(data, profile) {
  if (profile.mode !== 'group') return [];
  return data.dungeons.filter(d => d.levels && d.levels[0] <= profile.to && d.levels[1] >= profile.from)
    .sort((a, b) => a.levels[0] - b.levels[0] || a.levels[1] - b.levels[1] || (a.id < b.id ? -1 : 1));
}

/** Guide complet. Les sections sans donnée sourcée portent leur statut (data.gaps) : jamais de contenu inventé. */
export function recommend(data, input) {
  const check = validateProfile(data, input);
  if (!check.ok) return {ok: false, errors: check.errors, profile: check.profile};
  const profile = check.profile, cls = byId(data.classes, profile.class);
  const stages = planStages(data, profile);
  const zones = new Map(data.zones.map(z => [z.id, z]));
  const gaps = {...data.gaps};
  if (!profile.professions.length) { delete gaps.parallel; delete gaps.components; }
  if (profile.orientation !== 'pvp') delete gaps.pvp;
  if (!profile.spec) delete gaps.spec;
  return {
    ok: true, errors: [], profile,
    notes: byId(data.races, profile.race).start ? [] : ['start-zone-not-given'],
    stages: stages.map(s => ({...s, zone: s.zoneId ? zones.get(s.zoneId) : null, status: s.zoneId ? 'to-confirm' : 'not-given'})),
    dungeons: planDungeons(data, profile),
    specPaths: cls.specs, spec: profile.spec ? cls.specs.find(s => s.id === profile.spec) : null,
    professions: profile.professions.map(id => byId(data.professions, id)),
    pvp: profile.orientation === 'pvp' ? data.pvp : [],
    gaps,
  };
}
