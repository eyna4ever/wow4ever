"""V47 MM1 — contrôles du jeu de données du générateur de leveling (stdlib uniquement).
Lancer : python3 -m unittest tests/v47-leveling/test_leveling_mm1.py   (depuis la racine du dépôt)."""
import json, re, subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = json.loads((ROOT / 'pipeline/data/leveling/leveling-v47.json').read_text('utf-8'))
RT = json.loads((ROOT / 'wiki/leveling-data.json').read_text('utf-8'))
E = {e['id']: e for e in json.loads((ROOT / 'pipeline/data/entries-runtime-v43e.json').read_text('utf-8'))}
IDX = {e['id']: e for e in json.loads((ROOT / 'wiki/search-index.json').read_text('utf-8'))['entries']}


class LevelingMM1(unittest.TestCase):
    def test_rebuild_is_identical_and_runtime_equals_full(self):
        run = subprocess.run([sys.executable, str(ROOT / 'outils/v47/build_leveling.py'), '--check'], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr[-400:])
        self.assertEqual(RT, D)

    def test_races_classes_match_official_tables(self):
        self.assertEqual(len(D['races']), 10); self.assertEqual(len(D['classes']), 9)
        text = json.dumps(E['article-forever-races-classes']['article'], ensure_ascii=False)
        for r in D['races']:
            row = re.search(r'"en": "%s"\}, \{"fr": "[^"]*", "en": "([^"]*)"' % re.escape(r['e']), text)
            self.assertIsNotNone(row, r['id'])
            en = {c['id']: c['e'] for c in D['classes']}
            self.assertEqual(sorted(en[c] for c in r['classes']), sorted(x.strip() for x in row.group(1).split(',')), r['id'])
            self.assertIn(r['faction'], ('alliance', 'horde'))
        # six combinaisons annoncées comme nouvelles sont bien présentes
        has = lambda race, cls: cls in next(r for r in D['races'] if r['id'] == race)['classes']
        for race, cls in (('human', 'hunter'), ('dwarf', 'shaman'), ('gnome', 'priest'), ('orc', 'mage'), ('troll', 'warlock'), ('undead', 'paladin')):
            self.assertTrue(has(race, cls), (race, cls))
        self.assertFalse(has('night-elf', 'mage')); self.assertFalse(has('tauren', 'priest'))
        # Skyborne : Shaman côté Horde seulement, Mage côté Alliance seulement
        self.assertTrue(has('skyborne-windshaper', 'shaman') and not has('skyborne-windshaper', 'mage'))
        self.assertTrue(has('skyborne-high-order', 'mage') and not has('skyborne-high-order', 'shaman'))
        self.assertEqual([r['start'] for r in D['races'] if r['start']], [{'zone': 'ile-de-zephras', 'levels': [1, 12]}] * 2)

    def test_specs_are_the_official_talent_paths(self):
        for c in D['classes']:
            self.assertEqual(len(c['specs']), 3, c['id'])
            e = E[c['entry']]
            for s in c['specs']:
                self.assertIn(s['f'], e['description']['fr']); self.assertIn(s['e'], e['description']['en'])
            self.assertEqual(set(c), {'id', 'entry', 'f', 'e', 'u', 'specs'})   # aucun champ de conseil inventé

    def test_zones_and_quests_are_third_party_and_filtered(self):
        self.assertEqual(len(D['zones']), 50)
        ids = set()
        for z in D['zones']:
            self.assertIn(z['entry'], IDX)
            for q in z['quests']:
                qid, title, mn, lv, side, xp = q
                self.assertNotIn(qid, ids); ids.add(qid)
                self.assertTrue(1 <= lv and mn >= 0 and side in 'abh')
        st = D['stats']
        self.assertEqual(st['quests'], len(ids)); self.assertEqual(st['quests'] + sum(st['questsDropped'].values()), 3081)
        self.assertEqual([z['id'] for z in D['zones'] if z['capital']], sorted(['hurlevent', 'forgefer', 'darnassus', 'orgrimmar', 'fossoyeuse', 'thunder-bluff'], key=lambda s: [z['id'] for z in D['zones']].index(s)))
        self.assertEqual({z['id']: z['official'] for z in D['zones'] if z['official']}, {'ile-de-zephras': [1, 12], 'rives-claires': [35, 45]})

    def test_dungeons_levels_are_from_the_wiki_and_unknown_stay_null(self):
        off = [d for d in D['dungeons'] if d['status'] == 'official']
        self.assertEqual(len(off), 9)
        for d in D['dungeons']:
            self.assertEqual(d['players'], 5); self.assertIn(d['entry'], IDX)
            if d['levels'] is None: self.assertEqual(d['status'], 'to-confirm')       # « non indiqué » : jamais proposé
            else:
                m = re.search(r'levels? (\d+)(?:[–-](\d+))?', E[d['entry']]['description']['en'])
                self.assertEqual(d['levels'], [int(m.group(1)), int(m.group(2) or m.group(1))], d['id'])
        self.assertEqual(sorted(d['id'] for d in D['dungeons'] if d['levels'] is None), ['razorfen-downs', 'scholomance', 'stratholme', 'zul-farrak'])

    def test_gaps_declared_and_no_invented_fields_or_third_party_names(self):
        self.assertEqual(set(D['gaps']), {'gear', 'craftables', 'consumables', 'components', 'parallel', 'spec', 'pvp', 'progress'})
        self.assertEqual({k for k, g in D['gaps'].items() if g['status'] == 'non-indique'}, {'gear', 'craftables', 'consumables', 'parallel', 'spec', 'pvp'})
        self.assertEqual({p['kind'] for p in D['professions']}, {'primary-crafting', 'primary-gathering', 'secondary'}); self.assertEqual(len(D['professions']), 12)
        visible = json.dumps([D['note'], D['gaps'], D['messages']], ensure_ascii=False).lower()
        self.assertNotRegex(visible, r'eternadex|wowhead|wowdb|polestar|armurerie\s+api|openai|gpt')
        self.assertTrue(all(len(D['messages'][k]) == 2 for k in D['messages']))


if __name__ == '__main__':
    unittest.main()
