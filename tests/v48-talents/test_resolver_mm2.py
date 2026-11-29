"""V48 MM2 — résolution des variables des descriptions (stdlib uniquement). Lancer : python3 -m unittest tests/v48-talents/test_resolver_mm2.py"""
import json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'outils/v48'))
import spell_text as S

D = json.loads((ROOT / 'pipeline/data/talents/talents-v48.json').read_text('utf-8'))
E = lambda p, per=0, var=0, rad=0: {'points': p, 'variance': var, 'period': per, 'radius': rad}
FX = {1: {1: E(-1000), 2: E(25), 3: E(0), 4: E(-15, 3000, 0, 8.0)}, 2: {1: E(10, 3000)}, 7: {1: E(5), 2: E(7, 0, 2)}}
CTX = S.Ctx(FX.get, {1: 6000, 2: 12000, 7: 30000, 9: 90000}.get)
NI = S.PLACEHOLDER


class Resolver(unittest.TestCase):
    def r(self, text, spell=1, lang='en'): return S.resolve(text, spell, CTX, lang)

    def test_values_are_absolute_and_formatted(self):
        self.assertEqual(self.r('$s2% / $/1000;s1 sec / ${$s1/-1000}')[0], '25% / 1 sec / 1')
        self.assertEqual(self.r('$s4', 1)[0], '15'); self.assertEqual(self.r('$/1000;s1', 2, 'fr')[0], '0,01')
        self.assertEqual(self.r('${$s2*2+1} ${($s2+5)/3}')[0], '51 10')

    def test_duration_period_radius_total(self):
        self.assertEqual(self.r('$d')[0], '6 sec'); self.assertEqual(self.r('$d', 9)[0], '1.5 min'); self.assertEqual(S.resolve('$d', 9, CTX, 'fr')[0], '1,5 min')
        self.assertEqual(self.r('$o1 / $t1 / $a1', 2)[0], f'40 / 3 / {NI["en"]}')   # 10 × (12000/3000) ; période 3 s ; pas de rayon
        self.assertEqual(self.r('$a4')[0], '8'); self.assertEqual(self.r('$a1')[0], NI['en'])   # rayon absent -> non indiqué

    def test_other_spell_and_missing_values_become_placeholders(self):
        self.assertEqual(self.r('$7s1% for $7d, ${$d-1}s')[0], '5% for 30 sec, 5s')
        t, n = self.r('$99s1 $d $s3 $m2 $7m2 $h% $n $?s5[a][b] $proccooldown ${$SPFR*2}', 2)
        self.assertEqual(n, 9); self.assertNotIn('$', t); self.assertEqual(t.count(NI['en']), 9)
        self.assertEqual(self.r('$s3')[1], 1)   # valeur nulle = manquante
        self.assertEqual(self.r('$7m2')[1], 1)  # variance non nulle : minimum inconnu
        self.assertEqual(S.resolve('$s1 $h', 1, CTX, 'fr')[0], f'1000 {NI["fr"]}')

    def test_plurals_follow_last_known_number(self):
        self.assertEqual(self.r('$s2 $llevel:levels;')[0], '25 levels'); self.assertEqual(self.r('$7s1 $lpoint:points;', 7)[0], '5 points')
        one = S.Ctx({1: {1: E(1)}}.get, lambda s: None); self.assertEqual(S.resolve('$s1 $lpoint:points;', 1, one, 'en')[0], '1 point')
        self.assertEqual(S.resolve('$lx:y;', 1, one, 'en')[0], 'x/y')   # nombre inconnu : les deux formes, rien de deviné

    def test_color_codes_removed_and_expressions_safe(self):
        self.assertEqual(self.r('|cFFFFFFFFAxe:|r hit')[0], 'Axe: hit')
        self.assertEqual(S.parse_expr('2+3*4'), 14); self.assertIsNone(S.parse_expr('__import__("os")')); self.assertIsNone(S.parse_expr('1/0')); self.assertIsNone(S.parse_expr('(1+'))


class Data(unittest.TestCase):
    def descs(self):
        for t in D['talents']:
            for r in t['ranks']:
                if r['desc']: yield t, r

    def test_no_raw_token_left_and_status_matches_markers(self):
        n = 0
        for t, r in self.descs():
            n += 1
            for lg in ('en', 'fr'):
                txt = r['desc'][lg]
                if txt is None: continue
                self.assertNotIn('$', txt, t['id']); self.assertNotRegex(txt, r'\|[cCrR]')
            has = any(S.PLACEHOLDER[lg] in (r['desc'][lg] or '') for lg in ('en', 'fr'))
            self.assertEqual(r['status'] == 'partial', has, t['id'])
        self.assertEqual(n, D['coverage']['ranks_with_description'])

    def test_resolved_counts_reported(self):
        c = D['coverage']; self.assertEqual(c['descriptions_complete'], 467); self.assertEqual(c['descriptions_partial'], 51); self.assertEqual(c['placeholders_en'], c['placeholders_fr'])
        self.assertEqual(sum(1 for t, r in self.descs() if r['status'] == 'complete'), c['descriptions_complete'])

    def test_known_values_from_client(self):
        by = {t['name']['en']: t for t in D['talents'] if t['name']}
        self.assertIn('for 18 sec', by['Bestial Wrath']['ranks'][0]['desc']['en']); self.assertIn('50% additional damage', by['Bestial Wrath']['ranks'][0]['desc']['en'])
        self.assertIn('by 6 sec', by['Improved Shadow Word: Pain']['ranks'][0]['desc']['en']); self.assertIn('6\xa0s.', by['Improved Shadow Word: Pain']['ranks'][0]['desc']['fr'])
        self.assertIn('by 1 sec', by['Improved Taunt']['ranks'][0]['desc']['en'])

    def test_no_zero_effect_shown(self):
        for t, r in self.descs():
            self.assertNotRegex(r['desc']['en'], r'(?<![\d.])0(?:\.0+)?%', t['id'])


if __name__ == '__main__':
    unittest.main()
