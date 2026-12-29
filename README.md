# TLS 1.3 key exchange across two networks

[Interactive study](https://jingboyue.com/projects/tls/) · [One-page brief](brief.pdf) · [Selected slides](presentation/selected-results.pdf) · [Contributions](docs/contributions.md)

**How often did domains that supported hybrid key exchange also complete a classical handshake?** In November 2026, the proportion rounded to **9.2%** on both the campus and residential networks in Taiwan. The campus results varied considerably across Tranco rank ranges.

![Two networks, site estimates, disjoint rank bands and cumulative shares](figures/overview.gif)

This is the public analysis companion to a Purdue ECE 50877 team project. The main estimate concerns HTTPS over TCP. The study also covered QUIC and SMTP, with a different eligible population for each service.

| Explore the study | Materials |
| --- | --- |
| Research design and interpretation | [Study notes and source map](docs/study.md) · [Team and individual contributions](docs/contributions.md) |
| Original results slides | [Rank, services and paired observations](presentation/selected-results.pdf) |
| Site estimates and rank bands | [Counts](data/counts.csv) · [Python analysis](analyze.py) · [Animation renderer](animate.cjs) |
| Service and paired comparisons | [Tables](docs/comparisons.md) · [Services](data/services.csv) · [Matched observations](data/matched.csv) · [Python analysis](comparisons.py) |

## Two separate observations

| Network | Eligible domains | Classical completions | Share | Nominal 95% Wilson interval |
| --- | ---: | ---: | ---: | ---: |
| Campus | 50,294 | 4,650 | 9.246% | 9.00–9.50% |
| Residential | 50,450 | 4,656 | 9.229% | 8.98–9.48% |

The starting population was the Tranco top 100,000. Eligibility required a successful hybrid TLS 1.3 negotiation for HTTPS over TCP at that site. The numerator counts eligible domains that subsequently completed a classical X25519 handshake in a separate observation. Follow-up failures remain in the denominator. The two sites observed overlapping populations, so the rows should be read separately.

## Why the denominator matters

![Campus classical shares by Tranco rank, declining from 21.8% to 6.8%. The dashed line marks the overall share.](figures/rank.svg)

Among eligible campus domains, the share was **21.8%** in ranks 1–1,000 and **6.8%** in ranks 50,001–100,000. The latter group accounted for more than half the eligible domains. The overall rate uses the sum of the four numerators divided by the sum of their denominators.

### How the campus estimate changes with coverage

Each row below includes the earlier ranks. The percentages come from pooled counts, so they answer a different question than the four disjoint bands in the chart above.

| Tranco ranks included | Classical / eligible | Cumulative share |
| --- | ---: | ---: |
| 1–1,000 | 96 / 440 | 21.8% |
| 1–10,000 | 736 / 4,809 | 15.3% |
| 1–50,000 | 2,815 / 23,462 | 12.0% |
| 1–100,000 | 4,650 / 50,294 | 9.2% |

The intervals describe nominal binomial uncertainty. Shared infrastructure can correlate outcomes across domains. The observations describe the sampled domains and dates. They cannot establish the behavior of every client, the share of Internet traffic, or the security of a particular service.

## Reproduce the estimates and static figure

Use Python 3.9 or newer from the repository root. No packages, data downloads or network access are required.

```sh
python3 analyze.py --check
python3 comparisons.py --check
python3 -m unittest discover -s tests -v
python3 analyze.py
```

The two checks verify the static chart and comparison tables. The tests cover input bounds, partition totals, interval calculations and the values in the presentation. Run `python3 analyze.py` to regenerate the SVG and `python3 comparisons.py` to regenerate the Markdown tables. The [rank CSV](data/counts.csv) has two site totals and four campus subgroups. Summing all six rows would double-count observations.

## Rebuild the animation (optional)

[animate.cjs](animate.cjs) renders the animated overview from the output of `python3 analyze.py --json`. It uses Node.js and two graphics packages. To reproduce the GIF with the versions used for this release, run the following from the repository root with Node.js 24 and Python 3 on your path.

```sh
npm install --no-save --package-lock=false @napi-rs/canvas@0.1.100 sharp@0.35.6
node animate.cjs
```

The first command downloads the renderer dependencies. Rendering is offline. The layout uses Liberation Sans when available. System fonts can affect the appearance of labels. Set the `PYTHON` environment variable if your Python executable is named differently.

## Source and scope

Adam Fan, Daniel Tsai and Jingbo Yue. *Classical Key Exchange in Post-Quantum-Capable TLS Servers: A Large-Scale Measurement*. Purdue University, ECE 50877, Fall 2026. The two totals come from Section 4.1 and the four campus rows from Figure 3 of the final team report. The opening diagram adapts the sampling overview in Figure 2 for the listed-domain HTTPS subset. The rank plot shows only the campus series. The cumulative rates are derived from those four rows.

The [MIT license](LICENSE) applies to the new analysis, rendering and test code only. The slides and team materials are excluded. The original measurement software, individual observations and full report remain private.
