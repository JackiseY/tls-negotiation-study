# TLS 1.3 key exchange across two networks

[Project page](https://jingboyue.com/projects/#ece-50877) · [One-page brief](brief.pdf) · [Aggregate counts](data/counts.csv)

**How often did domains that supported hybrid key exchange also complete a classical handshake?** In November 2026, the proportion rounded to **9.2%** at both observation sites. The campus results varied considerably across Tranco rank ranges.

This repository reproduces selected HTTPS results from a Purdue ECE 50877 team project. It contains a new offline analysis of aggregate counts from the final report. The original course repository remains private.

## Two separate observations

| Network | Eligible domains | Classical completions | Share | Nominal 95% Wilson interval |
| --- | ---: | ---: | ---: | ---: |
| Campus | 50,294 | 4,650 | 9.246% | 9.00–9.50% |
| Residential | 50,450 | 4,656 | 9.229% | 8.98–9.48% |

The starting population was the Tranco top 100,000. Eligibility required a successful hybrid TLS 1.3 negotiation for HTTPS over TCP at that site. The numerator counts eligible domains that subsequently completed a classical X25519 handshake in a separate observation. Follow-up failures remain in the denominator. The two sites observed overlapping populations, so the rows should be read separately.

## Why the denominator matters

![Campus classical shares by Tranco rank, declining from 21.8% to 6.8%. The dashed line marks the overall share.](figures/rank.svg)

Among eligible campus domains, the share was **21.8%** in ranks 1–1,000 and **6.8%** in ranks 50,001–100,000. The latter group accounted for more than half the eligible domains. The overall rate uses the sum of the four numerators divided by the sum of their denominators.

The intervals describe nominal binomial uncertainty. Shared infrastructure can correlate outcomes across domains. The observations describe the sampled domains and dates. They cannot establish the behavior of every client, the share of Internet traffic, or the security of a particular service.

## Reproduce the figure

Use Python 3.9 or newer from the repository root. No packages, data downloads or network access are required.

```sh
python3 analyze.py --check
python3 -m unittest discover -s tests -v
python3 analyze.py
```

The first command prints the rates and verifies the checked-in SVG. The second checks the input bounds, partition totals, interval calculations and figure. The last regenerates the SVG. The CSV has two site totals and four campus subgroups. Summing all six rows would double-count observations.

## Source and scope

Adam Fan, Daniel Tsai and Jingbo Yue. *Classical Key Exchange in Post-Quantum-Capable TLS Servers: A Large-Scale Measurement*. Purdue University, ECE 50877, Fall 2026. The two totals come from Section 4.1 and the four campus rows from Figure 3 of the final team report.

This public edition covers the aggregate HTTPS comparison. The [MIT license](LICENSE) applies to the new analysis and test code. The underlying team report, original software and individual measurements are outside this release.
