#!/usr/bin/env python3
"""V47 MM1 : jeu de données du générateur de guides de leveling (déterministe, sans IA, stdlib uniquement).
Entrées déjà dans le dépôt, rien n'est inventé :
  - pipeline/data/entries-runtime-v43e.json : tableaux officiels « classes par race » (Blizzard), voies de talents des classes
    (description officielle), donjons (niveaux), zones (fourchette officielle quand elle est publiée), fiches PvP.
  - wiki/fr/sources-et-licences/donnees-polestar.json.gz : quêtes par zone (niveau, niveau minimal, camp, XP). Donnée tierce (GPL-3.0),
    statut « à confirmer » ; les quêtes dont le niveau ou le niveau minimal est en conflit avec l'index du wiki, sans niveau,
    ou répétables sont écartées.
  - pipeline/data/professions/professions-v46.json : identifiants et types de métiers (client).
Sorties : pipeline/data/leveling/leveling-v47.json (complet, lisible) et wiki/leveling-data.json (compact, chargé par la future page).
`--check` : compare au fichier validé (code de sortie 1 si différent)."""
import gzip, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_FULL = ROOT / 'pipeline/data/leveling/leveling-v47.json'
OUT_RT = ROOT / 'wiki/leveling-data.json'
MAX_LEVEL = 60                       # niveau maximal : les 9 donjons officiels vont jusqu'au niveau 60 (article des raids et donjons)
WINDOW = {'below': 3, 'above': 3}    # règle du moteur (pas une donnée du jeu) : une quête convient au niveau L si niveau_quête-3 <= L <= niveau_quête+3 et niveau_min <= L
CITIES = ('hurlevent', 'forgefer', 'darnassus', 'orgrimmar', 'fossoyeuse', 'thunder-bluff')   # capitales : pas des zones de progression

SPECS = {   # voies de talents, telles qu'écrites dans la description officielle de chaque classe (vérifié ci-dessous, FR et EN)
    'hunter': [('beast-mastery', 'Maîtrise des bêtes', 'Beast Mastery'), ('marksmanship', 'Précision', 'Marksmanship'), ('survival', 'Survie', 'Survival')],
    'druid': [('balance', 'Équilibre', 'Balance'), ('feral-combat', 'Combat farouche', 'Feral Combat'), ('restoration', 'Restauration', 'Restoration')],
    'priest': [('discipline', 'Discipline', 'Discipline'), ('holy', 'Sacré', 'Holy'), ('shadow', 'Ombre', 'Shadow')],
    'warrior': [('arms', 'Armes', 'Arms'), ('fury', 'Fureur', 'Fury'), ('protection', 'Protection', 'Protection')],
    'paladin': [('holy', 'Sacré', 'Holy'), ('protection', 'Protection', 'Protection'), ('retribution', 'Vindicte', 'Retribution')],
    'mage': [('arcane', 'Arcanes', 'Arcane'), ('fire', 'Feu', 'Fire'), ('frost', 'Givre', 'Frost')],
    'shaman': [('elemental', 'Élémentaire', 'Elemental Combat'), ('enhancement', 'Amélioration', 'Enhancement'), ('restoration', 'Restauration', 'Restoration')],
    'rogue': [('assassination', 'Assassinat', 'Assassination'), ('combat', 'Combat', 'Combat'), ('subtlety', 'Finesse', 'Subtlety')],
    'warlock': [('affliction', 'Affliction', 'Affliction'), ('demonology', 'Démonologie', 'Demonology'), ('destruction', 'Destruction', 'Destruction')],
}
GAPS = {   # sections du guide sans donnée sourcée dans le dépôt (affichées « non indiqué ») ou prévues pour la mission suivante (« a-venir »)
    'gear': ('non-indique', 'Équipement recommandé par niveau : non indiqué (aucune source de niveau d’objet ni de bonus d’objet dans le dépôt).',
             'Recommended gear per level: not given (no item-level or item-bonus source in the repository).'),
    'craftables': ('non-indique', 'Objets utiles à fabriquer : non indiqué (l’objet fabriqué par une recette n’est pas dans les données).',
                   'Useful craftable items: not given (the item a recipe makes is not in the data).'),
    'consumables': ('non-indique', 'Potions, élixirs et enchantements recommandés : non indiqué (aucun effet d’objet dans les données).',
                    'Recommended potions, elixirs and enchants: not given (no item effects in the data).'),
    'components': ('a-venir', 'Composants et compétence requise des recettes : données V46 disponibles, affichage prévu à la mission suivante.',
                   'Recipe components and required skill: V46 data available, display planned for the next micro-mission.'),
    'parallel': ('non-indique', 'Zones pour progresser en parallèle dans les métiers : non indiqué (aucun lieu de cueillette, de gisement ni de dépeçage sourcé).',
                 'Zones for levelling professions in parallel: not given (no sourced gathering, mining or skinning locations).'),
    'spec': ('non-indique', 'Conseils propres à la spécialisation : non indiqué (seuls les noms des voies de talents sont publiés officiellement).',
             'Specialisation advice: not given (only the talent-path names are officially published).'),
    'pvp': ('non-indique', 'Progression PvP : non indiquée (aucune donnée de leveling PvP sourcée) ; fiches PvP du wiki liées.',
            'PvP levelling: not given (no sourced PvP levelling data); related PvP wiki pages linked.'),
    'progress': ('a-venir', 'Suivi de progression (localStorage) : prévu à la mission suivante.',
                 'Progress tracking (localStorage): planned for the next micro-mission.'),
}

MESSAGES = {   # erreurs de validation et remarques du moteur, FR/EN (la page n'invente aucun texte)
    'faction': ('Choisis une faction.', 'Choose a faction.'),
    'race': ('Choisis une race.', 'Choose a race.'),
    'race-faction': ('Cette race n’appartient pas à la faction choisie.', 'This race does not belong to the chosen faction.'),
    'class': ('Choisis une classe.', 'Choose a class.'),
    'class-race': ('Cette combinaison race / classe n’existe pas.', 'This race / class combination does not exist.'),
    'spec': ('Cette voie de talents n’appartient pas à la classe choisie.', 'This talent path does not belong to the chosen class.'),
    'level-from': ('Niveau actuel : de 1 à 60.', 'Current level: 1 to 60.'),
    'level-to': ('Niveau souhaité : de 1 à 60.', 'Target level: 1 to 60.'),
    'level-order': ('Le niveau souhaité doit dépasser le niveau actuel.', 'The target level must be higher than the current level.'),
    'profession': ('Métier inconnu.', 'Unknown profession.'),
    'orientation': ('Orientation inconnue (PvE ou PvP).', 'Unknown orientation (PvE or PvP).'),
    'mode': ('Mode inconnu (solo ou groupe).', 'Unknown mode (solo or group).'),
    'start-zone-not-given': ('Zone de départ de cette race : non indiquée ; le parcours suit le nombre de quêtes adaptées.', 'Starting zone of this race: not given; the route follows the number of fitting quests.'),
}


def texts(o, lang):
    out = []
    def walk(x):
        if isinstance(x, dict):
            if isinstance(x.get(lang), str): out.append(x[lang])
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(o)
    return '\n'.join(out)


def build():
    entries = {e['id']: e for e in json.loads((ROOT / 'pipeline/data/entries-runtime-v43e.json').read_text('utf-8'))}
    urls = {e['id']: e['url'] for e in json.loads((ROOT / 'wiki/search-index.json').read_text('utf-8'))['entries']}
    pub = lambda e: e['status'] == 'published'

    # classes + voies de talents
    classes = []
    for e in entries.values():
        if e['category'] == 'classes' and e['subcategory'] == 'classes':
            cid = e['id'].replace('forever-class-', '')
            assert cid in SPECS, cid
            for sid, f, en in SPECS[cid]:
                assert f in e['description']['fr'] and en in e['description']['en'], (cid, sid)
            classes.append({'id': cid, 'entry': e['id'], 'f': e['title']['fr'], 'e': e['title']['en'], 'u': urls[e['id']],
                            'specs': [{'id': s, 'f': f, 'e': en} for s, f, en in SPECS[cid]]})
    classes.sort(key=lambda c: c['id'])
    assert len(classes) == 9 and {c['id'] for c in classes} == set(SPECS)
    cls_by_en = {c['e']: c['id'] for c in classes}

    # races : tableaux officiels « classes disponibles par race »
    art = entries['article-forever-races-classes']['article']
    tables = [b for s in art['sections'] for b in s['blocks'] if b['type'] == 'table']
    assert len(tables) == 2
    races = []
    for t in tables:
        faction = 'horde' if 'Horde' in t['caption']['en'] else 'alliance'
        for row in t['rows']:
            en, fr = row[0]['en'], row[0]['fr']
            ids = [cls_by_en[c.strip()] for c in row[1]['en'].split(',')]
            rid = re.sub(r'[^a-z]+', '-', en.lower().replace('(', '').replace(')', '')).strip('-')
            entry = 'forever-race-' + (rid if rid in ('human', 'dwarf', 'gnome', 'night-elf', 'orc', 'tauren', 'troll', 'undead') else 'skyborne')
            assert entry in entries, entry
            races.append({'id': rid, 'entry': entry, 'f': fr, 'e': en, 'faction': faction, 'classes': sorted(ids), 'u': urls[entry], 'start': None})
    assert len(races) == 10 and sum(r['faction'] == 'alliance' for r in races) == 5
    sky = entries['article-forever-skyborne']['article']
    assert 'Zephras Isle, levels 1–12' in texts(sky, 'en') and 'niveaux 1–12' in texts(sky, 'fr')
    for r in races:   # seule la race Skyborne a un départ officiel (île de Zéphras, niveaux 1–12) ; pour les autres : non indiqué
        if r['entry'] == 'forever-race-skyborne': r['start'] = {'zone': 'ile-de-zephras', 'levels': [1, 12]}

    # métiers
    pd = json.loads((ROOT / 'pipeline/data/professions/professions-v46.json').read_text('utf-8'))
    professions = [{'id': p['id'], 'f': p['name']['fr'], 'e': p['name']['en'], 'kind': p['kind'], 'u': urls[p['pageEntryId']]} for p in pd['professions']]

    # zones (quêtes tierces « à confirmer ») + fourchette officielle si publiée
    pol = json.loads(gzip.open(ROOT / 'wiki/fr/sources-et-licences/donnees-polestar.json.gz').read())
    zones, dropped = [], {'repeatable': 0, 'no-level': 0, 'conflict': 0}
    for e in sorted(entries.values(), key=lambda x: x['id']):
        if e['category'] != 'zones' or not e.get('article') or 'slug' not in e['article']: continue
        slug = e['article']['slug']['fr']
        if slug not in pol['zones']: continue
        rng = set(re.findall(r'(?:levels?|niveaux?) (\d+)[–-](\d+)', json.dumps(e['article'], ensure_ascii=False)))
        official = [int(rng.copy().pop()[0]), int(rng.copy().pop()[1])] if len(rng) == 1 else None
        qs = []
        for q in pol['zones'][slug]['quests']:
            conflict = {c['field'] for c in q['dedupe'].get('conflicts', [])} & {'level', 'min_level'}
            if q['repeatable']: dropped['repeatable'] += 1; continue
            if not q['level'] or q['min_level'] is None: dropped['no-level'] += 1; continue
            if conflict: dropped['conflict'] += 1; continue
            qs.append([q['id'], q['title_en'], q['min_level'], q['level'], {'alliance': 'a', 'horde': 'h', 'both': 'b'}[q['side']], q['xp']])
        qs.sort(key=lambda r: (r[3], r[2], r[0]))
        zones.append({'id': slug, 'entry': e['id'], 'f': e['title']['fr'], 'e': e['title']['en'], 'u': urls[e['id']],
                      'official': official, 'capital': slug in CITIES, 'quests': qs})
    assert len(zones) == 50 and all(c in {z['id'] for z in zones} for c in CITIES)

    # donjons de 5 joueurs : officiels (niveaux publiés) et classiques (base non officielle, « à confirmer »)
    dungeons = []
    for e in sorted(entries.values(), key=lambda x: x['id']):
        if e['category'] != 'instances' or e['subcategory'] not in ('donjon-annonce', 'donjon-classique'): continue
        official = e['subcategory'] == 'donjon-annonce'
        d = e['description']['en']
        m = re.search(r'Five-player dungeon, levels (\d+)[–-](\d+)', d) if official else re.search(r'bosses level (\d+)(?:[–-](\d+))?', d)
        lv = [int(m.group(1)), int(m.group(2) or m.group(1))] if m else None
        dungeons.append({'id': e['id'].replace('forever-dungeon-', ''), 'entry': e['id'], 'f': e['title']['fr'], 'e': e['title']['en'], 'u': urls[e['id']],
                         'levels': lv, 'basis': 'dungeon' if official else 'bosses', 'status': 'official' if official else 'to-confirm', 'players': 5})
    assert len(dungeons) == 22 and sum(d['status'] == 'official' for d in dungeons) == 9

    pvp = [{'entry': e['id'], 'f': e['title']['fr'], 'e': e['title']['en'], 'u': urls[e['id']]}
           for e in sorted(entries.values(), key=lambda x: x['id']) if e['category'] == 'pvp' and pub(e) and not e['id'].startswith('article-')]

    full = {
        'v': 1, 'game': 'World of Warcraft: Forever', 'maxLevel': MAX_LEVEL, 'window': WINDOW,
        'note': {'fr': 'Jeu de données V47 MM1 : règles déterministes, sans IA. Les quêtes viennent d’une base tierce (statut « à confirmer ») ; les classes par race, les voies de talents et les niveaux des 9 nouveaux donjons sont officiels. Tout ce qui manque reste « non indiqué ».',
                 'en': 'V47 MM1 dataset: deterministic rules, no AI. Quests come from a third-party database (status “to be confirmed”); races/classes, talent paths and the levels of the 9 new dungeons are official. Anything missing stays “not given”.'},
        'factions': [{'id': 'alliance', 'f': 'Alliance', 'e': 'Alliance'}, {'id': 'horde', 'f': 'Horde', 'e': 'Horde'}],
        'races': races, 'classes': classes, 'professions': professions, 'zones': zones, 'dungeons': dungeons, 'pvp': pvp,
        'messages': {k: {'f': f, 'e': en} for k, (f, en) in MESSAGES.items()},
        'gaps': {k: {'status': s, 'f': f, 'e': en} for k, (s, f, en) in GAPS.items()},
        'stats': {'zones': len(zones), 'quests': sum(len(z['quests']) for z in zones), 'questsDropped': dropped,
                  'dungeonsOfficial': 9, 'dungeonsToConfirm': 13, 'dungeonsWithoutLevel': sum(d['levels'] is None for d in dungeons)},
    }
    return full


def dump(o, compact):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':') if compact else None, indent=None if compact else 1) + '\n'


if __name__ == '__main__':
    full = build()
    full_s, rt_s = dump(full, False), dump(full, True)   # le fichier d'exécution reprend le jeu complet sans mise en forme
    if '--check' in sys.argv:
        ok = OUT_FULL.read_text('utf-8') == full_s and OUT_RT.read_text('utf-8') == rt_s
        print('identique' if ok else 'DIFFERENT'); sys.exit(0 if ok else 1)
    OUT_FULL.write_text(full_s, 'utf-8'); OUT_RT.write_text(rt_s, 'utf-8')
    print(json.dumps(full['stats'], ensure_ascii=False), OUT_RT.stat().st_size, 'octets (compact)')
