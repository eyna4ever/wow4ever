"""V46 MM4 — les 24 pages de recettes (FR/EN) affichent les origines MM3 du client.
Lancer : python3 -m unittest tests/v46-crafting/test_pages_mm4.py  (depuis la racine)."""
import json, re, unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = json.loads((ROOT / 'pipeline/data/professions/professions-v46.json').read_text('utf-8'))
IDX = {e['id']: e for e in json.loads((ROOT / 'wiki/search-index.json').read_text('utf-8'))['entries']}
ROW = re.compile(r'<tr id="(r-[^"]+)"><th scope="row">.*?</th><td>.*?</td><td>(.*?)</td><td>(.*?)</td><td>.*?</td><td>(.*?)</td></tr>', re.S)
KIND = {'recipe-item': {'fr': 'objet recette', 'en': 'recipe item'}, 'trainer': {'fr': 'formateur', 'en': 'trainer'},
        'unknown': {'fr': 'inconnu', 'en': 'unknown'}, 'reputation': {'fr': 'réputation', 'en': 'reputation'},
        'quest': {'fr': 'quête', 'en': 'quest'}, 'drop': {'fr': 'butin', 'en': 'drop'}, 'vendor': {'fr': 'vendeur', 'en': 'vendor'}}


class PagesMM4(unittest.TestCase):
    def test_twenty_four_pages_show_client_origins_and_noindex(self):
        n = 0
        for p in D['professions']:
            recs = {r['anchor']['fr']: r for r in D['recipes'] if r['profession'] == p['id']}
            recs.update({r['anchor']['en']: r for r in D['recipes'] if r['profession'] == p['id']})
            for lang in ('fr', 'en'):
                path = ROOT / 'wiki' / IDX[p['pageEntryId']]['url'][lang] / 'index.html'
                h = path.read_text('utf-8')
                self.assertNotIn('name="robots" content="noindex', h, path)
                self.assertIn('V46 MM4', h)
                rows = ROW.findall(h)
                self.assertEqual(len(rows), p['recipeCount'], path)
                for anc, kind, src, st in rows:
                    r = recs[anc]; a = r['acquisition']
                    self.assertEqual(kind, KIND[a['kind']][lang], (path, anc))
                    if a['kind'] == 'recipe-item':
                        self.assertEqual(src, a['source'][lang])
                        self.assertIn('non indiqué' if lang == 'fr' else 'not stated', src)
                        self.assertEqual(st, 'données du jeu' if lang == 'fr' else 'game data')
                    if a['kind'] == 'unknown':
                        self.assertEqual(st, 'données du jeu' if lang == 'fr' else 'game data')
                self.assertFalse(re.search(r'<td>données du jeu — obtention à confirmer</td>|<td>game data — acquisition to be confirmed</td>', h))
                n += 1
        self.assertEqual(n, 24)
        self.assertEqual(len(D['recipes']), 2153)
        self.assertEqual(len(D['clientOnlyRecipes']), 284)  # listées, pas ajoutées aux pages

    def test_counts_in_prose_and_index_match_dataset(self):
        ac = D['coverage']['total']['acquisition']
        self.assertEqual(ac, {'drop': 55, 'quest': 80, 'recipe-item': 1313, 'reputation': 174, 'trainer': 514, 'unknown': 15, 'vendor': 2})
        e = IDX['forever-professions-recipes-alchemy']
        self.assertIn('objet recette 121', e['description']['fr'])
        self.assertIn('recipe item 121', e['description']['en'])
        self.assertNotIn('inconnu 121', e['description']['fr'])
        self.assertIn('objet recette', (ROOT / 'wiki/fr/metiers/recettes-alchimie/index.html').read_text('utf-8'))
        # une recette avec prix d'achat, pour les captures
        h = (ROOT / 'wiki/fr/metiers/recettes-alchimie/index.html').read_text('utf-8')
        self.assertIn('prix d’achat 5 pa', h)
        self.assertIn('purchase price 5s', (ROOT / 'wiki/en/professions/alchemy-recipes/index.html').read_text('utf-8'))

    def test_search_detail_untouched_and_no_third_party_in_new_text(self):
        # search-detail n'indexe pas le texte d'origine : on ne l'a pas modifié
        # (vérifié par l'absence de « objet recette » / « recipe item » comme type d'obtention dans r)
        for lang, needle in (('fr', 'objet recette'), ('en', 'recipe item')):
            d = json.loads((ROOT / f'wiki/search-detail-{lang}.json').read_text('utf-8'))
            self.assertFalse(any(needle == (x[0] if isinstance(x, list) else '') for x in d['r']))
        # le texte ajouté (source d'objet recette, historique MM4) ne cite aucun site tiers
        for r in D['recipes']:
            if r['acquisition']['kind'] == 'recipe-item':
                blob = json.dumps(r['acquisition']['source'], ensure_ascii=False).lower()
                self.assertNotRegex(blob, r'eternadex|wowhead|wowdb|polestar')


if __name__ == '__main__':
    unittest.main()
