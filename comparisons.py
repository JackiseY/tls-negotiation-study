"""Build tables for slides 11 and 12 from the team's aggregate counts."""
import argparse
import csv
from dataclasses import dataclass
from pathlib import Path

from analyze import read_counts, validate

ROOT = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Observation:
    labels: tuple
    denominator: int
    numerator: int

    def __post_init__(self):
        if not self.labels or not all(self.labels):
            raise ValueError("Missing population label")
        if self.denominator <= 0 or not 0 <= self.numerator <= self.denominator:
            raise ValueError("Invalid cohort counts")

    @property
    def rate(self):
        return self.numerator / self.denominator


def load_table(path, columns):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream)
        if next(reader, None) != columns:
            raise ValueError(f"Unexpected header in {path.name}")
        result = []
        for row in reader:
            if len(row) != len(columns):
                raise ValueError(f"Unexpected column count at line {reader.line_num}")
            result.append(Observation(tuple(row[:-2]), int(row[-2]), int(row[-1])))
    index = {r.labels[0]: r for r in result}
    if not result or len(index) != len(result):
        raise ValueError("Missing or repeated comparison")
    return index


def cohorts():
    services = load_table(ROOT / "data/services.csv",
                          ["service", "site", "unit", "eligible", "classical"])
    matched = load_table(ROOT / "data/matched.csv",
                         ["comparison", "unit", "eligible_in_both", "switches"])
    campus, _ = validate(read_counts())
    tcp = services["HTTPS over TCP"]
    if (tcp.numerator, tcp.denominator) != (campus.classical, campus.eligible):
        raise ValueError("Campus count mismatch between tables")
    if services["HTTPS over QUIC"].denominator != matched["TCP vs QUIC (residential)"].denominator:
        raise ValueError("Matched population mismatch")
    return services, matched


def markdown():
    services, matched = cohorts()
    lines = [
        "# Service populations and paired comparisons",
        "",
        "These tables use aggregate observations from the November 2026 project. "
        "See the [source slides](../presentation/selected-results.pdf) and "
        "[measurement notes](study.md) for the population definitions.",
        "",
        "## Classical completions by service",
        "",
        "| Service | Site | Unit | Classical / eligible | Share |",
        "| --- | --- | --- | ---: | ---: |",
    ]
    for row in services.values():
        labels = " | ".join(row.labels)
        lines.append(f"| {labels} | {row.numerator:,} / {row.denominator:,} | {row.rate:.1%} |")
    lines.extend([
        "",
        "Each row uses a different population. The matched QUIC sample also includes "
        "www names. A direct comparison of these percentages cannot isolate a transport effect.",
        "",
        "## Changes within matched populations",
        "",
        "A switch means that the same name had an explicit classical outcome in one "
        "observation and a request for hybrid key exchange in the other. The denominator "
        "includes names eligible in both observations. A failed connection is never a switch.",
        "",
        "| Comparison | Unit | Switches / eligible in both | Switch share |",
        "| --- | --- | ---: | ---: |",
    ])
    for row in matched.values():
        labels = " | ".join(row.labels).replace("top 10000", "top 10,000")
        lines.append(f"| {labels} | {row.numerator:,} / {row.denominator:,} | {row.rate:.3%} |")
    lines.extend([
        "",
        "The 32 switches in the first row comprise 24 changes in one direction and eight "
        "in the other. The switch share and overall classification agreement in Table 5 "
        "of the team report have different denominators. They are not complements.",
        "",
        "Rebuild this page with `python3 comparisons.py`.",
    ])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = ROOT / "docs/comparisons.md"
    content = markdown()
    if args.check:
        if output.read_text(encoding="utf-8") != content:
            raise SystemExit("Run python3 comparisons.py to update the tables.")
    else:
        output.write_text(content, encoding="utf-8")
