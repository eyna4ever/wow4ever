"""V46 MM1 — contrôles ciblés du jeu de données pipeline/data/professions/professions-v46.json (stdlib uniquement).
Lancer : python3 -m unittest tests/v46-crafting/test_professions_mm1.py   (depuis la racine du dépôt)."""
import json, re, subprocess, sys, unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = json.loads((ROOT / 'pipeline/data/professions/professions-v46.json').read_text('utf-8'))
RT = {e['id']: e for e in json.loads((ROOT / 'pipeline/data/entries-runtime-v43e.json').read_text('utf-8'))}
IDX = {e['id'] for e in json.loads((ROOT / 'wiki/search-index.json').read_text('utf-8'))['entries']}
ACQ = {'unknown', 'trainer', 'reputation', 'quest', 'drop', 'vendor', 'recipe-item'}   # recipe-item : ajouté en MM3 (client)
STATUS = {'game-data', 'game-data-acquisition-unconfirmed', 'to-confirm'}


class ProfessionsMM1(unittest.TestCase):
    def test_rebuild_is_identical(self):
        run = subprocess.run([sys.executable, str(ROOT / 'outils/v46/build_professions.py'), '--check'], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr[-600:])

    def test_professions_match_published_pages(self):
        self.assertEqual([p['id'] for p in D['professions']], ['alchemy', 'blacksmithing', 'enchanting', 'engineering', 'leatherworking', 'tailoring', 'cooking', 'first-aid', 'fishing', 'mining', 'herbalism', 'skinning'])
        for p in D['professions']:
            self.assertIn(p['pageEntryId'], IDX)
            rows = [r for s in RT[p['pageEntryId']]['article']['sections'] for b in s['blocks'] if b['type'] == 'table' for r in b['rows']]
            mine = [r for r in D['recipes'] if r['profession'] == p['id']]
            self.assertEqual(len(mine), len(rows), p['id'])
            self.assertEqual(p['recipeCount'], len(rows))
            # MM3 : une origine « inconnu » des pages publiées peut avoir été renseignée par le client (champ origin = client-*) ; toute autre origine reste identique aux pages
            self.assertEqual(Counter(ACQ_FR[r[2]['fr']] for r in rows), Counter('unknown' if r['acquisition'].get('origin') else r['acquisition']['kind'] for r in mine), p['id'])
        self.assertEqual(len(D['recipes']), 2153)

    def test_ids_and_names(self):
        ids = [r['id'] for r in D['recipes']]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(re.fullmatch(r'rcp:[a-z-]+:[a-z0-9-]+', i) for i in ids))
        for r in D['recipes']:
            self.assertTrue(r['name']['fr'].strip() and r['name']['en'].strip(), r['id'])
            self.assertNotIn('](', r['name']['fr'] + r['name']['en'])
            self.assertIn(r['acquisition']['kind'], ACQ); self.assertIn(r['status'], STATUS)
            self.assertTrue(r['skill'] is None or 1 <= r["skill"] <= 375, r['id'])
        self.assertEqual(len({m['id'] for m in D['materials']}), len(D['materials']))

    def test_reagents_are_real_materials(self):
        mats = {m['itemId']: m for m in D['materials']}
        n = alt = 0
        for r in D['recipes']:
            if r['reagents'] is None: continue
            self.assertTrue(r['reagents'], r['id'])
            for c0 in r['reagents']:
              for c in [c0] + c0.get('or', []):
                n += 1
                alt += bool(c0.get('or')) and c is not c0
                self.assertIn(c['itemId'], mats, r['id']); self.assertIsInstance(c['qty'], int); self.assertGreaterEqual(c['qty'], 1)
                self.assertIn(r['profession'], mats[c['itemId']]['usedBy'])
        self.assertGreater(n, 7000)
        self.assertEqual(alt, 34)  # « A ou B » : 34 alternatives publiées (cuir 15, forge 8, couture 8, enchantement 2, alchimie 1), jamais comptées comme composants obligatoires
        # reagent-less recipes are listed honestly as null, never as an empty or guessed list (campsite objects, no client reagents)
        self.assertEqual(sorted(r['name']['en'] for r in D['recipes'] if r['reagents'] is None), ['Basic Campfire', 'Basic Campfire', 'Expert Campfire', 'Fishing Bowl', 'Journeyman Campfire'])
        for m in D['materials']:
            self.assertEqual(m['nameKnown'], bool(m['name']['fr'] and m['name']['en']), m['id'])
            self.assertTrue(m['nameKnown'] or (m['name']['fr'] is None and m['name']['en'] is None))
        # fiches « Objets » (produits fabriqués) jamais utilisées comme composant : comptées, non masquées
        self.assertEqual(sum(not m['usedBy'] for m in D['materials']), D['coverage']['total']['materialsNotUsedAsReagent'])

    def test_trainers_are_consistent_and_flagged(self):
        by = {r['id']: r for r in D['recipes']}
        self.assertEqual(len(D['trainers']), 9)
        for t in D['trainers']:
            self.assertEqual((t['status'], t['source']), ('to-confirm', 'forever-db-unofficial'))
            for x in t['recipesTaught']:
                for rid in x['recipeIds']:
                    self.assertEqual(by[rid]['profession'], t['profession'])
                    self.assertIn(t['id'], by[rid]['acquisition']['trainerIds'])
        linked = sum(bool(r['acquisition']['trainerIds']) for r in D['recipes'])
        self.assertEqual(linked, D['coverage']['total']['recipesWithTrainerNpc'])
        self.assertLess(linked, 0.1 * len(D['recipes']))  # partial coverage is stated, not hidden

    def test_no_invented_character_fields_and_gaps_declared(self):
        text = json.dumps(D, ensure_ascii=False)
        for key in ('"class"', '"spec"', '"specialization"', '"characterLevel"', '"recommend', '"playerLevel"'):
            self.assertNotIn(key, text)
        for k in ('classSpecRecommendation', 'levelingGuide', 'trainerLocations', 'resourceLocations', 'output'):
            self.assertIn(k, D['gaps'])
        tot = D['coverage']['total']
        self.assertEqual(sum(tot['acquisition'].values()), tot['recipes'])
        self.assertEqual(tot['unlinkedMaterialIds'], [])
        self.assertEqual(sum(c['recipes'] for c in D['coverage']['perProfession']), tot['recipes'])

    def test_no_third_party_site_name_in_text_fields(self):
        text = json.dumps(D, ensure_ascii=False).lower()
        for name in ('wowhead', 'wiki.gg', 'classicdb', 'warcraftlogs'):
            self.assertNotIn(name, text)


ACQ_FR = {'inconnu': 'unknown', 'formateur': 'trainer', 'réputation': 'reputation', 'quête': 'quest', 'butin': 'drop', 'vendeur': 'vendor'}

if __name__ == '__main__':
    unittest.main()
