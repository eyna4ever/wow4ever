"""V49 MM1 — contrôles du jeu de données de l'atlas (stdlib uniquement).
Lancer : python3 -m unittest tests/v49-atlas/test_atlas_mm1.py   (depuis la racine du dépôt)."""
import json, re, subprocess, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CAT = json.loads((ROOT / 'pipeline/data/atlas/atlas-v49.json').read_text('utf-8'))
MARK = json.loads((ROOT / 'pipeline/data/atlas/markers-v49.json').read_text('utf-8'))
REC = {m['id']: m for m in MARK['markers']}
CARTA = ROOT / 'wiki/assets/carte'


class AtlasMM1(unittest.TestCase):
    def test_rebuild_is_identical_when_sources_present(self):
        run = subprocess.run(['python3', str(ROOT / 'outils/v49/build_atlas.py'), '--check'], capture_output=True, text=True)
        if run.returncode != 0 and re.search(r'FileNotFoundError|No such file', run.stderr or ''):
            self.skipTest('sources hors dépôt absentes (normal sur une copie propre)')
        self.assertEqual(run.returncode, 0, (run.stdout + run.stderr)[-500:])

    def test_schema_and_stable_unique_ids(self):
        self.assertEqual(CAT['schema'], 'wk-atlas/1')
        self.assertEqual(CAT['client_build'], '1.60.1.70862')
        self.assertEqual(len(REC), CAT['counts']['markers'])
        self.assertEqual(len(REC), len(MARK['markers']))
        self.assertTrue(all(re.match(r'(npc|object|npcslug|zone|instance):', i) for i in REC))
        self.assertEqual(len(CAT['categories']), 20)

    def test_one_entity_many_locations_no_duplicate_sheet(self):
        boar = REC['npc:3098']
        self.assertGreaterEqual(len(boar['locations']), 2)
        self.assertEqual(boar['name']['en'], 'Mottled Boar')
        self.assertEqual(boar['category'], 'creature')
        # aucun second enregistrement pour le même id
        self.assertEqual(sum(1 for m in MARK['markers'] if m['id'] == 'npc:3098'), 1)

    def test_locations_come_from_existing_map_pins(self):
        """Aucune coordonnée inventée : chaque position d'un npc/object est un repère déjà dans donnees.json."""
        pins = {}
        for p in CARTA.glob('*/donnees.json'):
            mid = int(p.parent.name)
            for pin in json.loads(p.read_text())['pins']:
                pins.setdefault(f"{pin['k']}:{pin['id']}", []).append((mid, round(float(pin['x']), 2), round(float(pin['y']), 2)))
        checked = 0
        for rec in MARK['markers']:
            if rec['kind'] not in ('npc', 'object') or not rec.get('locations'):
                continue
            src = pins.get(rec['id'])
            self.assertIsNotNone(src, rec['id'])
            have = {(L['map'], L['x'], L['y']) for L in rec['locations']}
            allowed = set(src)
            self.assertTrue(have <= allowed, rec['id'])
            checked += 1
            if checked >= 400:
                break
        self.assertGreaterEqual(checked, 400)

    def test_status_and_official_zone_names(self):
        allowed = {'confirmed', 'estimated', 'unavailable'}
        for rec in MARK['markers']:
            self.assertIn(rec['status'], allowed, rec['id'])
            for v in (rec.get('fields') or {}).values():
                self.assertIn(v, allowed)
        orgrimmar = next(m for m in MARK['markers'] if m['id'] == 'zone:orgrimmar' or (m['kind'] == 'zone' and (m['name'].get('en') == 'Orgrimmar')))
        self.assertEqual(orgrimmar['status'], 'confirmed')
        self.assertEqual(orgrimmar['name']['fr'], 'Orgrimmar')
        self.assertFalse(orgrimmar.get('locations'))  # pas de centroïde dans les sources
        official_dungeons = [m for m in MARK['markers'] if m['kind'] == 'instance' and m['status'] == 'confirmed']
        self.assertEqual(len(official_dungeons), 9)

    def test_classification_from_existing_names_only(self):
        copper = next(m for m in MARK['markers'] if m.get('name', {}).get('en') == 'Copper Vein')
        self.assertEqual(copper['category'], 'resource-ore')
        self.assertTrue(copper.get('locations'))
        plague = next((m for m in MARK['markers'] if m.get('name', {}).get('en') == 'Plaguebloom'), None)
        self.assertIsNotNone(plague); self.assertEqual(plague['category'], 'resource-herb')
        inn = next(m for m in MARK['markers'] if (m.get('name') or {}).get('en', '').startswith('Innkeeper '))
        self.assertEqual(inn['category'], 'service'); self.assertEqual(inn['subcategory'], 'inn')

    def test_coverage_math_and_chunks(self):
        cov, counts = CAT['coverage']['all'], CAT['counts']
        self.assertEqual(cov['n'], counts['markers'])
        self.assertEqual(cov['with_coords'], counts['with_locations'])
        self.assertEqual(cov['confirmed'] + cov['estimated'] + cov['unavailable'], cov['n'])
        self.assertEqual(sum(CAT['coverage']['by_category'][c['id']]['n'] for c in CAT['categories']), counts['markers'])
        self.assertEqual(len(CAT['manifest']['chunks']), 50)
        for mid in CAT['manifest']['chunks']:
            p = ROOT / 'pipeline/data/atlas/zones' / f'{mid}.json'
            self.assertTrue(p.exists(), mid)
            chunk = json.loads(p.read_text())
            self.assertEqual(chunk['map'], int(mid))
            self.assertTrue(all('id' in m and 'category' in m for m in chunk['markers']))
        # Hyjal / Rives Claires : carte présente, aucun repère communautaire
        hyjal = next(z for z in CAT['zones'] if (z['name'] or {}).get('en') == 'Mount Hyjal')
        self.assertIsNotNone(hyjal['map'])
        pins = json.loads((CARTA / str(hyjal['map']) / 'donnees.json').read_text())['pins']
        self.assertEqual(pins, [])

    def test_no_third_party_site_names(self):
        blob = (ROOT / 'pipeline/data/atlas/atlas-v49.json').read_text().lower()
        for name in ('wowhead', 'polestar', 'forever-db', 'cmangos', 'icy-veins', 'classicdb', 'wowdb'):
            self.assertNotIn(name, blob, name)
        self.assertIn('à confirmer', blob)


if __name__ == '__main__':
    unittest.main()
