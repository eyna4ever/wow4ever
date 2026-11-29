"""t476u/t477u/t478u drop-rate aggregation: no invented rates, ≈ averages, Forever precedence."""
import unittest
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline" / "lib"))
from loot_rates import aggregate_rates, format_rate, normalize_percent, round_sensible


class LootRates(unittest.TestCase):
    def test_unknown_is_empty(self):
        self.assertIsNone(aggregate_rates([]))
        self.assertIsNone(aggregate_rates([{"rate": None, "origin": "classic"}]))
        self.assertIsNone(aggregate_rates([{"rate": "", "origin": "classic"}]))
        self.assertIsNone(format_rate(None, approx=True))

    def test_single_classic_is_approximate(self):
        out = aggregate_rates([{"rate": 12, "origin": "classic", "kind": "observed", "n": 80}])
        self.assertEqual(out["display"], "≈ 12 %")
        self.assertTrue(out["approx"])
        self.assertIn("Classic", out["tooltip"])
        self.assertIn("n=80", out["tooltip"])
        self.assertEqual(out["sourceCount"], 1)

    def test_official_forever_has_no_approx_and_takes_precedence(self):
        out = aggregate_rates([
            {"rate": 20, "origin": "classic", "kind": "observed"},
            {"rate": 15, "origin": "atlasloot", "kind": "observed"},
            {"rate": 10, "origin": "forever-official", "official_forever": True, "kind": "official"},
        ])
        self.assertEqual(out["display"], "10 %")
        self.assertFalse(out["approx"])
        self.assertEqual(out["precedence"], "forever-official")
        self.assertEqual(out["value"], 10)

    def test_average_of_two_classic_sources(self):
        out = aggregate_rates([
            {"rate": 10, "origin": "classic"},
            {"rate": 14, "origin": "atlasloot"},
        ])
        self.assertEqual(out["display"], "≈ 12 %")
        self.assertEqual(out["value"], 12)
        self.assertTrue(out["approx"])
        self.assertEqual(out["kind"], "average")
        self.assertIn("moyenne de 2 sources", out["tooltip"])
        self.assertIn("Classic", out["tooltip"])
        self.assertIn("AtlasLoot", out["tooltip"])

    def test_weighted_average_by_sample_size(self):
        # (10*100 + 20*300) / 400 = 17.5 -> 17.5
        out = aggregate_rates([
            {"rate": 10, "origin": "classic", "n": 100},
            {"rate": 20, "origin": "atlasloot", "n": 300},
        ])
        self.assertTrue(out["weighted"])
        self.assertEqual(out["value"], 17.5)
        self.assertEqual(out["display"], "≈ 17.5 %")
        self.assertIn("pondérée", out["tooltip"])

    def test_mixed_sample_sizes_are_unweighted(self):
        out = aggregate_rates([
            {"rate": 10, "origin": "classic", "n": 100},
            {"rate": 20, "origin": "atlasloot"},
        ])
        self.assertFalse(out["weighted"])
        self.assertEqual(out["value"], 15)

    def test_fraction_unit(self):
        self.assertEqual(normalize_percent(0.25, unit="fraction"), 25)
        out = aggregate_rates([{"rate": 0.25, "unit": "fraction", "origin": "classic"}])
        self.assertEqual(out["value"], 25)

    def test_never_invent_zero_for_missing(self):
        self.assertIsNone(normalize_percent(None))
        # an explicit 0 is a real recorded rate, but we still do not use it as a placeholder
        self.assertEqual(normalize_percent(0), 0.0)

    def test_sensible_rounding(self):
        self.assertEqual(round_sensible(12.04), 12)
        self.assertEqual(round_sensible(0.04), 0.04)
        self.assertEqual(round_sensible(0.44), 0.4)


if __name__ == "__main__":
    unittest.main()
