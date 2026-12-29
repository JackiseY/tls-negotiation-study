import unittest

from comparisons import ROOT, Observation, cohorts, markdown


class ComparisonTests(unittest.TestCase):
    def test_slide_11(self):
        services, _ = cohorts()
        self.assertEqual([(r.numerator, r.denominator) for r in services.values()],
                         [(4650, 50294), (5073, 56378), (72, 778)])
        self.assertEqual([f"{r.rate:.1%}" for r in services.values()],
                         ["9.2%", "9.0%", "9.3%"])

    def test_slide_12_and_table_5(self):
        _, pairs = cohorts()
        self.assertEqual([(r.numerator, r.denominator) for r in pairs.values()],
                         [(32, 4410), (17, 49161), (2, 54102), (23, 56378)])

    def test_invalid_observations(self):
        for counts in [(0, 0), (1, -1), (2, 3)]:
            with self.assertRaises(ValueError):
                Observation(("sample",), *counts)

    def test_generated_tables(self):
        self.assertEqual(markdown(), (ROOT / "docs/comparisons.md").read_text(encoding="utf-8"))
