"""Summarize a fixed set of historical HTTPS counts. Python 3.9+, offline."""

import argparse
import csv
import json
from dataclasses import dataclass
from math import sqrt
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parent
Z = NormalDist().inv_cdf(0.975)


@dataclass(frozen=True)
class Count:
    site: str
    start: int
    end: int
    eligible: int
    classical: int

    def __post_init__(self):
        if not (1 <= self.start <= self.end <= 100_000):
            raise ValueError("Rank bounds must fall within the study population")
        if not 0 <= self.classical <= self.eligible <= self.end - self.start + 1:
            raise ValueError("Counts are incompatible with the rank range")
        if self.eligible == 0:
            raise ValueError("The proportion requires a positive denominator")

    @property
    def rate(self):
        return self.classical / self.eligible

    @property
    def interval(self):
        """Nominal 95% Wilson score interval, without continuity correction."""
        n, p = self.eligible, self.rate
        scale = 1 + Z**2 / n
        center = (p + Z**2 / (2*n)) / scale
        radius = Z * sqrt(p*(1-p)/n + Z**2/(4*n**2)) / scale
        # Avoid rounding just inside the parameter space at the boundaries.
        low = 0.0 if self.classical == 0 else center - radius
        high = 1.0 if self.classical == n else center + radius
        return low, high


def validate(rows):
    totals = [r for r in rows if (r.start, r.end) == (1, 100_000)]
    if len(totals) != 2 or {r.site for r in totals} != {"Campus", "Residential"}:
        raise ValueError("Expected one overall row for each of the two sites")
    campus = next(r for r in totals if r.site == "Campus")
    bands = sorted((r for r in rows if r not in totals), key=lambda r: r.start)
    bounds = [(1, 1000), (1001, 10000), (10001, 50000), (50001, 100000)]
    if any(r.site != "Campus" for r in bands) or [(r.start, r.end) for r in bands] != bounds:
        raise ValueError("Expected the four disjoint campus rank ranges in Figure 3")
    for key in ("eligible", "classical"):
        if sum(getattr(r, key) for r in bands) != getattr(campus, key):
            raise ValueError(f"Campus {key} counts do not reconcile")
    return campus, bands


def read_counts(path=ROOT / "data/counts.csv"):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        keys = ["rank_start", "rank_end", "eligible", "classical"]
        if reader.fieldnames != ["site", *keys]:
            raise ValueError("Unexpected column names")
        rows = []
        for record in reader:
            if None in record or None in record.values():
                raise ValueError(f"Wrong number of columns at line {reader.line_num}")
            rows.append(Count(record["site"], *(int(record[k]) for k in keys)))
    validate(rows)
    return rows


def cumulative(bands):
    """Pool disjoint campus bands by adding counts before taking the ratio."""
    eligible = classical = 0
    for band in bands:
        eligible += band.eligible
        classical += band.classical
        yield Count("Campus", 1, band.end, eligible, classical)


def animation_data(rows):
    campus, bands = validate(rows)
    home = next(r for r in rows if r.site == "Residential")

    def pack(r):
        return dict(site=r.site, start=r.start, end=r.end, eligible=r.eligible,
                    classical=r.classical, rate=r.rate, interval=r.interval)

    return {"sites": [pack(campus), pack(home)], "bands": list(map(pack, bands)),
            "pooled": list(map(pack, cumulative(bands)))}


def figure(rows):
    campus, bands = validate(rows)
    if any(row.interval[1] > 0.30 for row in bands):
        raise ValueError("The report chart uses a fixed 0–30% axis")
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="720" '
             'viewBox="0 0 1080 720" role="img" aria-labelledby="title desc">',
             '<title id="title">Classical key exchange by Tranco rank</title>',
             '<desc id="desc">Campus HTTPS observations among hybrid-capable domains. '
             'Whiskers show nominal 95% Wilson intervals.</desc>',
             '<rect width="1080" height="720" fill="#fff9ec"/>',
             '<g font-family="Liberation Sans, Arial, Helvetica, sans-serif" fill="#30231e">']

    def label(x, y, size, value, color="#30231e", anchor="start", weight=400):
        family = 'Georgia, Liberation Serif, serif' if size == 60 else 'inherit'
        parts.append(f'<text font-family="{family}" x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                     f'text-anchor="{anchor}" fill="{color}">{value}</text>')

    def line(x, y, a, b, color, width=2, dash="none"):
        parts.append(f'<line x1="{x:.2f}" y1="{y}" x2="{a:.2f}" y2="{b}" '
                     f'stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')

    # Linear axis. Leave room to the right for the percentage column.
    def xpos(fraction):
        return 338 + 1800 * fraction

    soft, wine, ochre = "#67564a", "#982545", "#975610"
    label(46, 78, 60, "Classical key exchange", weight=700)
    label(48, 137, 37, "TLS 1.3   /   Campus HTTPS", soft)
    label(1031, 137, 38, f"Overall {campus.rate:.1%}", ochre, "end", 700)
    line(48, 171, 1032, 171, "#30231e")
    label(48, 238, 34, "Tranco rank", soft)
    for tick in range(0, 31, 10):
        x = xpos(tick/100)
        label(x, 238, 32, f"{tick}%", soft, "middle")
        line(x, 260, x, 602, "#dacebb")
    x = xpos(campus.rate)
    line(x, 260, x, 602, ochre, 4, "10 8")
    for i, row in enumerate(bands):
        y = 300 + 87*i
        low, high = map(xpos, row.interval)
        label(48, y+13, 34, f"{row.start:,}–{row.end:,}")
        line(xpos(0), y, xpos(row.rate), y, "#eac4c3", 16)
        line(low, y, high, y, wine, 5)
        for edge in (low, high):
            line(edge, y-13, edge, y+13, wine, 3)
        parts.append(f'<circle cx="{xpos(row.rate):.2f}" cy="{y}" r="7" fill="#982545"/>')
        label(1031, y+14, 41, f"{row.rate:.1%}", wine, "end", 700)
    line(48, 620, 1032, 620, "#30231e")
    label(48, 680, 35, f"{campus.eligible:,} eligible domains", soft)
    label(1031, 680, 35, "95% Wilson intervals", soft, "end")
    return "\n".join([*parts, "</g></svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true", help="Verify the committed chart")
    modes.add_argument("--json", action="store_true", help="Print the animation data")
    args = parser.parse_args()
    rows = read_counts()
    if args.json:
        print(json.dumps(animation_data(rows)))
        return
    for r in rows:
        low, high = r.interval
        print(f"{r.site:11} {r.start:>6,}–{r.end:>7,}   {r.classical:>5,}/{r.eligible:>6,}"
              f"   {r.rate:>7.3%}   [{low:.2%}, {high:.2%}]")
    path = ROOT / "figures/rank.svg"
    svg = figure(rows)
    if args.check:
        if path.read_text(encoding="utf-8") != svg:
            raise SystemExit("Chart differs from the current data. Run python3 analyze.py.")
    else:
        path.parent.mkdir(exist_ok=True)
        path.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
