"""V48 MM1 — contrôles du jeu de données des talents (stdlib uniquement ; aucun fichier hors dépôt requis).
Lancer : python3 -m unittest tests/v48-talents/test_talents_mm1.py   (depuis la racine du dépôt)."""
import collections, json, re, subprocess, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = (ROOT / 'pipeline/data/talents/talents-v48.json').read_text('utf-8')
assert RAW == (ROOT / 'wiki/talents-data.json').read_text('utf-8'), 'copie runtime différente'
D = json.loads(RAW)
TAL = {t['id']: t for t in D['talents']}; TREE = {t['id']: t for t in D['trees']}; CLS = {c['id']: c for c in D['classes']}
LEVELING = json.loads((ROOT / 'pipeline/data/leveling/leveling-v47.json').read_text('utf-8'))


class TalentsMM1(unittest.TestCase):
    def test_model_and_versioning(self):
        self.assertEqual(D['schema'], 'wk-talents/1'); self.assertEqual(D['client_build'], '1.60.1.70862'); self.assertEqual(D['tree_version'], 'forever-70862-2')
        self.assertEqual((len(D['classes']), len(D['trees']), len(D['talents'])), (9, 27, 432))
        self.assertEqual(D['recommended_builds']['status'], 'non indiqué'); self.assertEqual(D['coverage']['recommended_builds'], 0)
        self.assertEqual(D['rules']['tier_points']['status'], 'à confirmer'); self.assertEqual((D['rules']['level_cap']['value'], D['rules']['level_cap']['status']), (60, 'à confirmer'))

    def test_classes_trees_match_v47_official_tables(self):
        v47 = {c['id']: c for c in LEVELING['classes']}
        self.assertEqual(sorted(c['name']['en'].lower() for c in D['classes']), sorted(c['e'].lower() for c in LEVELING['classes']))
        for c in D['classes']:
            self.assertTrue(c['name']['fr'] and c['name']['en']); trees = [t for t in D['trees'] if t['class'] == c['id']]
            self.assertEqual(len(trees), 3); self.assertEqual(sorted(t['order'] for t in trees), [0, 1, 2])
        self.assertEqual(len({t['key'] for t in D['trees']}), 27)
        self.assertTrue(all(t['name']['en'] and t['name']['fr'] for t in D['trees']))

    def test_talent_structure(self):
        pos = collections.Counter((t['tree'], t['tier'], t['col']) for t in D['talents'])
        self.assertEqual(max(pos.values()), 1)
        for t in D['talents']:
            self.assertIn(t['tree'], TREE); self.assertIn(t['tier'], range(7)); self.assertIn(t['col'], range(4))
            self.assertEqual(t['max'], len(t['ranks'])); self.assertTrue(1 <= t['max'] <= 5)
            if t['prereq']:
                p = TAL[t['prereq']['talent']]
                self.assertEqual(p['tree'], t['tree']); self.assertEqual(t['prereq']['rank'], p['max'])  # client : dernier rang
            if t['name']: self.assertTrue(t['name']['en'] and t['name']['fr'])

    def test_points_by_level_from_client(self):
        p = D['rules']['points_by_level']; self.assertEqual(len(p), 80)
        self.assertEqual((p[8], p[9], p[59], p[79]), (0, 1, 51, 71)); self.assertEqual(D['rules']['points_first_level'], 10)
        self.assertTrue(all(b - a in (0, 1) for a, b in zip(p, p[1:])))

    def test_coverage_block_matches_data(self):
        c = D['coverage']; T = D['talents']
        self.assertEqual(c['talents_named'], sum(1 for t in T if t['name'])); self.assertEqual(c['talents_without_name'], sum(1 for t in T if not t['name']))
        self.assertEqual(c['ranks_total'], sum(t['max'] for t in T))
        self.assertEqual(c['ranks_with_description'] + c['ranks_without_description'], c['ranks_total'])
        self.assertEqual(c['ranks_with_description'], sum(1 for t in T for r in t['ranks'] if r['desc']))
        self.assertEqual((c['classes'], c['trees'], c['talents']), (9, 27, 432))
        self.assertEqual(len(D['gaps']), 4)
        self.assertEqual(c['descriptions_complete'] + c['descriptions_partial'], c['ranks_with_description'])

    def test_no_invention_and_no_third_party_text(self):
        for t in D['talents']:
            for r in t['ranks']:
                if r['desc'] is None: continue
                self.assertTrue(r['desc']['en'])
        low = RAW.lower()
        for bad in ('wowhead', 'wowdb', 'classic.', 'retail', 'icy-veins', 'method.gg', 'petopia', 'tbc.'):
            self.assertNotIn(bad, low.replace('aucune donnée retail/classic transposée', ''))
        self.assertNotIn('"password', low); self.assertNotIn('secret', low)

    def test_extraction_script_reproduces_file_when_client_tables_present(self):
        run = subprocess.run(['python3', str(ROOT / 'outils/v48/extract_talents.py'), '--check'], capture_output=True, text=True)
        if run.returncode != 0 and re.search(r'FileNotFoundError|No such file', run.stderr):
            self.skipTest('fichiers client hors dépôt absents (normal sur une copie propre)')
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr[-400:])

    def test_node_core_suite(self):
        run = subprocess.run(['node', '--test', str(ROOT / 'tests/v48-talents/talent-core.test.mjs')], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, (run.stdout + run.stderr)[-800:])


if __name__ == '__main__':
    unittest.main()
