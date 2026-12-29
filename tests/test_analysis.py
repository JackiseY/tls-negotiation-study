import unittest
from dataclasses import replace
from xml.etree import ElementTree

from analyze import Count, ROOT, figure, read_counts, validate


class SummaryTests(unittest.TestCase):
    def setUp(self):
        self.rows = read_counts()
        self.campus, self.bands = validate(self.rows)

    def test_report_totals(self):
        totals = {r.site: (r.classical, r.eligible) for r in self.rows if r.start == 1 and r.end == 100000}
        self.assertEqual(totals, {"Campus": (4650, 50294), "Residential": (4656, 50450)})

    def test_rank_rates_and_weighting(self):
        self.assertEqual([f"{r.rate:.1%}" for r in self.bands],
                         ["21.8%", "14.6%", "11.1%", "6.8%"])
        self.assertAlmostEqual(self.campus.rate, 0.092456356623)
        self.assertEqual(validate(self.rows[::-1]), (self.campus, self.bands))

    def test_interval_against_reference_values(self):
        low, high = self.campus.interval
        self.assertAlmostEqual(low, 0.0899558049)
        self.assertAlmostEqual(high, 0.0950191600)
        for x in (0, 10):
            r = Count("Campus", 1, 10, 10, x)
            self.assertTrue(0 <= r.interval[0] <= r.rate <= r.interval[1] <= 1)

    def test_bad_rows(self):
        for changes in (dict(eligible=0), dict(classical=-1), dict(classical=441),
                        dict(eligible=1001), dict(start=1001)):
            with self.assertRaises(ValueError):
                replace(self.bands[0], **changes)

    def test_broken_partitions(self):
        for rows in [self.rows[:-1], self.rows + self.bands,
                     self.rows + [self.campus],
                     self.rows[:-1] + [replace(self.bands[-1], classical=1836)]]:
            with self.assertRaises(ValueError):
                validate(rows)

    def test_chart_matches_data(self):
        text = figure(self.rows)
        self.assertEqual((ROOT / "figures/rank.svg").read_text(encoding="utf-8"), text)
        self.assertEqual(len(ElementTree.fromstring(text).findall(".//{*}circle")), 4)


if __name__ == "__main__":
    unittest.main()
