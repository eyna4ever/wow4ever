"""V49 catalog search: Gamon and full coverage of held entities, without inventing data."""
import json, re, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'wiki/assets/search'
MAN = json.loads((OUT / 'catalog-v49.json').read_text())
GA = json.loads((OUT / 'v49/ga.json').read_text())


def fold(s):
    import unicodedata
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', re.sub(r'[^\w+%]+', ' ', s)).strip()


class CatalogTest(unittest.TestCase):
    def setUp(self):
        self.rows = {r[0]: r for r in GA['e']}

    def test_manifest_and_size_budget(self):
        self.assertEqual(MAN['schema'], 'wk-search-catalog/1')
        self.assertGreaterEqual(MAN['total'], 50000)
        self.assertEqual(MAN['minQuery'], 2)
        sizes = [c['b'] for c in MAN['chunks'].values()]
        self.assertLessEqual(max(sizes), 400_000)
        self.assertIn('ga', MAN['chunks'])
        for name in (OUT / 'v49').glob('*.json'):
            self.assertRegex(name.name, r'^[a-z0-9_]{1,4}\.json$', name.name)

    def test_gamon_is_searchable(self):
        rec = self.rows.get('npc:6466')
        self.assertIsNotNone(rec, 'Gamon (npc:6466) absent du paquet ga')
        self.assertEqual(rec[1], 'npc')
        self.assertEqual(rec[2], 'Gamon')
        self.assertEqual(rec[3], 'Gamon')
        self.assertEqual(rec[6], 'orgrimmar')
        self.assertIn(rec[4], ('Orgrimmar',))
        self.assertIn(rec[5], ('Orgrimmar',))
        self.assertEqual(rec[8], 'e')  # forever-db : à confirmer
        self.assertIn('fr/guides/atlas-mondial/?', rec[7])
        self.assertIn('z=orgrimmar', rec[7])
        self.assertIn('m=npc%3A6466', rec[7])

    def test_counts_cover_required_types(self):
        c = MAN['counts']
        for typ in ('npc', 'creature', 'quest', 'vendor', 'trainer', 'service',
                    'treasure', 'ore', 'herb', 'instance', 'poi', 'zone',
                    'item', 'recipe', 'mount', 'pet', 'toy', 'object'):
            self.assertGreater(c.get(typ, 0), 0, typ)
        # at least the atlas NPCs + forever-db remainder
        self.assertGreaterEqual(c['npc'], 7000)
        self.assertGreaterEqual(c['item'], 19000)
        self.assertGreaterEqual(c['recipe'], 2153)
        self.assertEqual(sum(c.values()), MAN['total'])

    def test_search_index_stays_light(self):
        si = json.loads((ROOT / 'wiki/search-index.json').read_text())
        self.assertEqual(len(si['entries']), 3127)
        blob = json.dumps(si).lower()
        self.assertNotIn('gamon', blob)

    def test_no_third_party_names_in_pages_or_catalog_copy(self):
        # Catalog JSON is data, not a public page; page modules must not name third-party sites.
        header = (ROOT / 'wiki/wk-header.js').read_text()
        mod = (ROOT / 'wiki/wk-search-catalog.mjs').read_text()
        for text in (header, mod):
            low = text.lower()
            self.assertNotIn('wowhead', low)
            self.assertNotIn('polestar', low)
            self.assertNotIn('forever-db', low)
            self.assertNotIn('forever-db', text)

    def test_official_item_and_recipe_present(self):
        # Worn Shortsword is client ItemSparse id 25
        wi = json.loads((OUT / f"v49/{fold('Worn')[:2]}.json").read_text())
        ids = {r[0]: r for r in wi['e']}
        rec = ids.get('item:25')
        self.assertIsNotNone(rec)
        self.assertEqual(rec[8], 'c')  # official client name
        recs = json.loads((OUT / 'v49/el.json').read_text()) if (OUT / 'v49/el.json').exists() else {'e': []}
        # elixir of minor force recipe id starts with rcp:
        found = [r for r in recs['e'] if r[0].startswith('rcp:') and 'elixir of minor force' in r[3].lower()]
        self.assertTrue(found, 'recette officielle absente')
        self.assertEqual(found[0][8], 'c')

    def test_community_whitelist(self):
        app = (ROOT / 'community/app.py').read_text()
        self.assertIn('wk-search-catalog.mjs', app)
        self.assertIn('assets/search/', app)
        self.assertIn('catalog-v49', app)
        pat = re.compile(r'assets/search/(?:catalog-v49\.json|v49/[a-z0-9_]{1,4}\.json)')
        self.assertTrue(pat.fullmatch('assets/search/catalog-v49.json'))
        self.assertTrue(pat.fullmatch('assets/search/v49/ga.json'))
        self.assertIsNone(pat.fullmatch('assets/search/v49/../secret.json'))

    def test_header_loads_catalog_lazily(self):
        h = (ROOT / 'wiki/wk-header.js').read_text()
        self.assertIn("wk-search-catalog.mjs?v=491e07", h)
        self.assertIn('searchCatalog', h)
        self.assertIn("item.href ? 'a' : 'div'", h)
        self.assertIn('dataset.wkId', h)
