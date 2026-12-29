# From a ranked list to a domain-level estimate

[Project overview](../README.md) · [Selected presentation slides](../presentation/selected-results.pdf) · [Service and paired results](comparisons.md)

## Research question

The study asked how frequently a domain that demonstrated support for hybrid key exchange also completed a separate TLS 1.3 handshake with classical key exchange. The public analysis summarizes historical observations from two networks in Taiwan. It counts each listed domain once within an observation site for the principal HTTPS estimate.

## How the population changed

The October pilot covered the top 10,000 entries. The November round extended the list to 100,000. Restricting the November campus observations to the top 10,000 yields 736 classical completions among 4,809 eligible domains (15.3%). The remaining 90,000 list entries contributed 3,914 completions among 45,485 eligible domains (8.6%). Pooling these two groups gives 4,650 of 50,294 (9.2%).

Both the 15.3% and 9.2% estimates above use November observations. Reading the difference as a time trend would confound the composition of the list with the month of observation. The [matched results](comparisons.md) address a separate question about changes for the same names.

## Observation units

| Dates in 2026 | Observation | Counting unit |
| --- | --- | --- |
| November 25–26 | HTTPS over TCP, campus and residential | Listed domains for the primary result. Paired web comparisons also include www names. |
| November 27 | Campus mail service | Distinct mail exchanger hostnames eligible for the SMTP comparison |
| November 28 | Residential web comparison across transports | Web names matched across TCP and QUIC |

The matched QUIC comparison uses 56,378 web names. Restricting the observations to listed domains alone changes the population to 27,760. The public comparison table follows the matched web-name definition in slide 11.

## Accounting for incomplete observations

At the campus site, the 50,294 eligible domains include 4,650 classical completions, 45,622 hybrid completions and 22 incomplete follow-ups. Dropping the incomplete cases would change the denominator. The same convention applies to the residential estimate, which includes seven incomplete follow-ups among 50,450 eligible domains.

A listed domain is not necessarily an independently operated server. Multiple names can share infrastructure. The nominal Wilson intervals illustrate count uncertainty under a binomial model and do not correct for such clustering.

## Source map

| Material | Team report or presentation | Public artifact |
| --- | --- | --- |
| Site totals and rank bands | Section 4.1, Figure 3 and slide 7 | [Counts](../data/counts.csv) · [Static figure](../figures/rank.svg) |
| Separate service populations | Section 4 and slide 11 | [Service counts](../data/services.csv) |
| Matched comparisons | Table 5 and slide 12 | [Paired counts](../data/matched.csv) |
| Cumulative rank cutoffs | Derived from the four campus rows in Figure 3 | [Animation](../figures/overview.gif) |

The [three-page excerpt](../presentation/selected-results.pdf) retains the original page numbers. The October–November denominator of 4,410 comes from Table 5. Slide 12 shows only the switch count for this comparison.
