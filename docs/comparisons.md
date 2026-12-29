# Service populations and paired comparisons

These tables use aggregate observations from the November 2026 project. See the [source slides](../presentation/selected-results.pdf) and [measurement notes](study.md) for the population definitions.

## Classical completions by service

| Service | Site | Unit | Classical / eligible | Share |
| --- | --- | --- | ---: | ---: |
| HTTPS over TCP | Campus | Listed domains | 4,650 / 50,294 | 9.2% |
| HTTPS over QUIC | Residential | Matched web names | 5,073 / 56,378 | 9.0% |
| SMTP STARTTLS | Campus | Mail exchanger names | 72 / 778 | 9.3% |

Each row uses a different population. The matched QUIC sample also includes www names. A direct comparison of these percentages cannot isolate a transport effect.

## Changes within matched populations

A switch means that the same name had an explicit classical outcome in one observation and a request for hybrid key exchange in the other. The denominator includes names eligible in both observations. A failed connection is never a switch.

| Comparison | Unit | Switches / eligible in both | Switch share |
| --- | --- | ---: | ---: |
| October vs November (top 10,000) | Listed domains | 32 / 4,410 | 0.726% |
| Campus vs residential (Nov 25) | Web names | 17 / 49,161 | 0.035% |
| Campus vs residential (Nov 26) | Web names | 2 / 54,102 | 0.004% |
| TCP vs QUIC (residential) | Web names | 23 / 56,378 | 0.041% |

The 32 switches in the first row comprise 24 changes in one direction and eight in the other. The switch share and overall classification agreement in Table 5 of the team report have different denominators. They are not complements.

Rebuild this page with `python3 comparisons.py`.
