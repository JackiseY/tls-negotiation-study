import unittest
import re
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from analyze import Count, ROOT, animation_data, cumulative, figure, read_counts, validate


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

    def test_original_rank_counts(self):
        self.assertEqual([(b.classical, b.eligible) for b in self.bands],
                         [(96, 440), (640, 4369), (2079, 18653), (1835, 26832)])

    def test_accumulated_counts(self):
        pooled = list(cumulative(self.bands))
        self.assertEqual(pooled[-1], self.campus)
        self.assertEqual([(r.classical, r.eligible) for r in pooled[1:3]],
                         [(736, 4809), (2815, 23462)])
        self.assertEqual([f"{r.rate:.1%}" for r in pooled],
                         ["21.8%", "15.3%", "12.0%", "9.2%"])

    def test_animation_series(self):
        data = animation_data(self.rows[::-1])
        self.assertEqual(data["pooled"][-1], data["sites"][0])
        self.assertEqual([r["site"] for r in data["sites"]], ["Campus", "Residential"])
        self.assertEqual([r["start"] for r in data["bands"]], [1, 1001, 10001, 50001])

    def test_csv_width(self):
        source = (ROOT / "data/counts.csv").read_text(encoding="utf-8")
        with TemporaryDirectory() as directory:
            path = Path(directory) / "counts.csv"
            for replacement in ["", ",4650,extra"]:
                path.write_text(source.replace(",4650", replacement), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "columns at line 2"):
                    read_counts(path)

    def test_axis_bounds(self):
        exaggerated = [replace(row, classical=row.eligible) for row in self.rows]
        with self.assertRaisesRegex(ValueError, "axis"):
            figure(exaggerated)

    def test_interactive_rank_inputs(self):
        page = (ROOT / "explorer.html").read_text(encoding="utf-8")
        obs = re.findall(r'data-n="([0-9]+)" data-x="([0-9]+)"', page)
        self.assertEqual([(int(n), int(x)) for n,x in obs],
                         [(b.eligible, b.classical) for b in self.bands])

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
