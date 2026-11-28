"""V46 MM3 — contrôles ciblés des origines de recettes issues du client (stdlib uniquement).
Lancer : python3 -m unittest tests/v46-crafting/test_origins_mm3.py   (depuis la racine du dépôt)."""
import json, re, subprocess, sys, unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = json.loads((ROOT / 'pipeline/data/professions/professions-v46.json').read_text('utf-8'))
CO = json.loads((ROOT / 'pipeline/data/professions/client-origins-v46.json').read_text('utf-8'))
RT = json.loads((ROOT / 'wiki/crafting-data.json').read_text('utf-8'))
TOOLS = Path('/workspace/wowkipedia-v21-elite/collections-v41/outils')


class OriginsMM3(unittest.TestCase):
    def test_counts_before_after(self):
        ac = D['coverage']['total']['acquisition']
        self.assertEqual(ac, {'drop': 55, 'quest': 80, 'recipe-item': 1313, 'reputation': 174, 'trainer': 514, 'unknown': 15, 'vendor': 2})
        self.assertEqual(sum(ac.values()), 2153)
        # parmi les 1329 origines « inconnu » de MM1 : 1313 objet recette, 1 apprise avec le métier ; 15 restent inconnues ; aucune n'est devenue vendeur / butin / quête
        up = [r for r in D['recipes'] if r['acquisition'].get('origin')]
        self.assertEqual(Counter((r['acquisition']['origin'], r['acquisition']['kind']) for r in up), Counter({('client-recipe-item', 'recipe-item'): 1313}))
        # MM4 : le +1 « appris avec le métier » (minage : fonte du cuivre) est désormais un formateur dans les pages publiées ; 15 inconnus restent
        self.assertEqual(ac['trainer'] + ac['recipe-item'] + ac['unknown'], 514+1313+15)
        self.assertEqual(len(up) + ac['unknown'] + 1, 1329)

    def test_client_origin_rows_are_client_data_not_to_confirm(self):
        for r in D['recipes']:
            a = r['acquisition']
            if not a.get('origin'): continue
            self.assertEqual(r['status'], 'game-data', r['id'])           # donnée du client : jamais « à confirmer »
            self.assertTrue(r['client']['learnedFromItems'] or r['client']['autoLearn'], r['id'])
            self.assertEqual(a['zone'], None); self.assertEqual(a['trainerIds'], [] if a['origin'] == 'client-auto-learn' else a['trainerIds'])
            if a['kind'] == 'recipe-item':
                self.assertIsNone(a['itemSource'])                          # le client ne dit pas où s'obtient l'objet
                self.assertIn('non indiqué', a['source']['fr']); self.assertIn('not stated', a['source']['en'])
                self.assertRegex(a['source']['fr'], r'«'); self.assertNotRegex(json.dumps(a), r'eternadex|Forever DB|à confirmer')
        # les 15 restantes n'ont rien dans le client : ni objet recette, ni apprentissage automatique
        for r in D['recipes']:
            if r['acquisition']['kind'] == 'unknown':
                self.assertTrue(not r.get('client') or (not r['client']['learnedFromItems'] and not r['client']['autoLearn']), r['id'])
                self.assertIsNone(r['acquisition']['source'])

    def test_no_invented_source_types(self):
        text = json.dumps(D['recipes'], ensure_ascii=False)
        self.assertNotIn('"discovery"', text)                                 # le client ne distingue pas la découverte
        for r in D['recipes']:
            if r['acquisition'].get('origin'): self.assertNotIn(r['acquisition']['kind'], ('vendor', 'drop', 'quest'))

    def test_recipe_items_are_real_client_items(self):
        n = 0
        for r in D['recipes']:
            for i in (r.get('client') or {}).get('learnedFromItems', []):
                n += 1
                self.assertGreater(i['itemId'], 0); self.assertTrue(i['name']['fr'] and i['name']['en'])
                self.assertIsInstance(i['buyPrice'], int); self.assertIsInstance(i['bindOnPickup'], bool)
        self.assertGreater(n, 1600)
        self.assertEqual(D['coverage']['total']['recipesWithClientRecipeItem'], sum(bool((r.get('client') or {}).get('learnedFromItems')) for r in D['recipes']))
        # une réputation exigée vient du client : faction + rang
        reps = [i for r in D['recipes'] for i in (r.get('client') or {}).get('learnedFromItems', []) if 'reputation' in i]
        self.assertTrue(reps and all(i['reputation']['faction']['fr'] and i['reputation']['standing']['en'] for i in reps))

    def test_material_card_counts_reconciled_exactly(self):
        mm = [m for m in D['materials'] if 'cardCountReconciliation' in m]
        self.assertEqual(len(mm), 252); self.assertEqual(D['coverage']['total']['materialsWhereCardRecipeCountDiffers'], 252)
        self.assertEqual(D['coverage']['total']['materialsCardCountReconciled'], 252)
        for m in mm:
            c = m['cardCountReconciliation']
            self.assertEqual(c['cardCount'], c['clientSpellsOfPublishedRecipes'] + c['clientOnlyRecipes'] + c['sameNameVariants'], m['id'])
            self.assertEqual(c['unexplained'], 0); self.assertEqual(c['publishedRecipes'], sum(m['usedBy'].values()))
        self.assertEqual(len(D['clientOnlyRecipes']), 284)
        published = {r['id'] for r in D['recipes']}
        self.assertTrue(all(x['status'] == 'game-data' and x['reagents'] for x in D['clientOnlyRecipes']))
        self.assertEqual(len(published), 2153)                                # aucune recette ajoutée aux pages / au calculateur

    def test_runtime_matches_dataset(self):
        self.assertIn('recipe-item', RT['kinds'])
        for fr, r in zip(D['recipes'], RT['recipes']):
            self.assertEqual(RT['kinds'][r['k']], fr['acquisition']['kind'])
            if fr['acquisition']['kind'] == 'recipe-item': self.assertEqual((r['sf'], r['se']), (fr['acquisition']['source']['fr'], fr['acquisition']['source']['en']))
        ui = (ROOT / 'wiki/wk-crafting.mjs').read_text('utf-8')
        self.assertEqual(len(re.findall(r"'recipe-item': '", ui)), 2)         # libellé FR et EN du filtre
        self.assertIn('wk-crafting.mjs?v=46mm3', (ROOT / 'wiki/wk-header.js').read_text('utf-8'))

    def test_extraction_is_reproducible_when_client_cache_present(self):
        if not (TOOLS / 'load.py').exists(): self.skipTest('cache client absent de cette machine')
        run = subprocess.run([sys.executable, str(ROOT / 'outils/v46/extract_client_origins.py'), '--check'], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr[-500:])


if __name__ == '__main__':
    unittest.main()
