# D3 · earlier failures did not consistently save time

**Decision: do not advance sensitivity as the default scheduler.** On four
historical regressions, warm sensitivity ordering reduced geometric mean
wall time by 10.4% versus collection order, by 2.3% versus changed-function
coverage, and took 4.2% longer than shortest-first. The [registered
rule](PROTOCOL.md) required at least 10% improvement and a majority of wins
against both collection order and changed coverage. The latter comparison
had two wins and two losses. Cold sensitivity cost **2.27×** collection order.

[All timing tables](TABLES.md) · [Raw records](results.json) · [Replay](README.md)

## What actually failed

| Repository and behavior | Introducing commit | Fix | Eligible | Failing | Test source |
|---|---|---|---:|---:|---|
| Humanize, byte formatting | [fb61d5a](https://github.com/python-humanize/humanize/commit/fb61d5a) | [2968d44](https://github.com/python-humanize/humanize/commit/2968d44) | 70 | 4 | Fix suite |
| Click, chaining through end of input | [262bdf0](https://github.com/pallets/click/commit/262bdf0) | [2a0e3ba](https://github.com/pallets/click/commit/2a0e3ba) | 15 | 3 | Parent suite |
| attrs, nested instance replacement | [fe6eb31](https://github.com/python-attrs/attrs/commit/fe6eb31) | [f10d050](https://github.com/python-attrs/attrs/commit/f10d050) | 12 | 2 | Fix suite |
| Packaging, hashing a copied release | [1676a10](https://github.com/pypa/packaging/commit/1676a10) | [a33b294](https://github.com/pypa/packaging/commit/a33b294) | 715 | 2 | Parent plus two later tests |

All 812 eligible tests passed on each case's parent and fixed versions.
The introducing versions produced 11 failing items. All four cases met
the triplet contract. No case was removed. The benchmark ran **196 fresh
pytest processes** for timed observations, seven randomized blocks of seven
methods on four repositories. The baseline and verification runs are separate.
The protocol was pushed in 14ff3f9 and timing code in 5910131 before scoring.

## First failing rank and warm wall time

Each entry shows one-based rank and median milliseconds including startup,
collection, prioritization and the failure report.

| Case | Collection | Changed functions | Sensitivity | Shortest first |
|---|---:|---:|---:|---:|
| Humanize | 59 / 125.68 | 59 / 125.82 | 2 / 121.49 | 2 / 120.25 |
| **Click** | 11 / 147.89 | 11 / 141.30 | 11 / 142.03 | 3 / 133.56 |
| attrs | 11 / 211.07 | 4 / 206.86 | 4 / 210.31 | 10 / 205.63 |
| Packaging | 714 / 241.01 | 139 / 181.88 | 21 / 167.98 | 3 / 156.53 |

**Click is the only wholly pre-existing test contract.** Its parent already
asserted successful execution of the pipeline. The introducing commit changed
that assertion. Replaying the original contract, sensitivity found the same
failure at the same position as collection order. All 15 tests reached the
changed code. The 5.86 ms median wall difference alone is weak evidence,
particularly given startup variability. Both line-coverage policies found
a failure first.

The largest absolute gain came from Packaging. Its two later regression
tests were appended at the end. This placement disadvantages collection
order. Sensitivity saved 73.03 ms versus that order and 13.90 ms versus
changed functions. Additional coverage reached a failure fourth but spent
54.66 ms ordering the suite with this straightforward greedy implementation.
This illustrates the cost of ranking. It is not a bound on optimized
coverage implementations.

## Interpretation and limits

The Humanize rank improvement saved about four milliseconds end to end.
On attrs a seven-position improvement saved less than one millisecond.
Short tests leave little scope to recover startup time. Computing a fresh
sensitivity profile added 187–383 ms per case. Reported cold costs are
additive estimates from one profile, not separately timed end-to-end jobs.

The four cases are independent project examples selected by hand. The
repetitions do not turn them into 196 independent defects. The
three backported suites assume access to tests that arrived after the
regression. Ordering uses the original test neighborhood, so future test
placement can affect both scoring and baseline rank. The source-line
adapter covers only the affected module and test-call phase. It does not
measure native LLVM overhead or whole-repository CI. Timings were collected
locally on Darwin arm64, CPython 3.12.16. No measured speedup justifies
skipping tests or changing the shipped CI policy.

## Exploratory checks after scoring

Removing Packaging reduced the warm advantage over collection order from
10.4% to 2.6% and over changed-function coverage from 2.3% to 0.4%.
Shortest-first still won on geometric mean time in every three-project subset.

To isolate test placement, we shuffled collection order 200 times per project
(seed 2027), recomputed neighbors and tie breaks on parent traces, and looked
up the first known failing item. These are simulated ranks with fixed failure
identities. We did not rerun or time the shuffled suites.

| Case | Median shuffled rank | Changed functions | Sensitivity | Sensitivity wins / ties / losses vs changed |
|---|---:|---:|---:|---:|
| Humanize | 11.5 | 11.5 | 1 | 188 / 12 / 0 |
| Click | 3 | 3 | 3 | 0 / 200 / 0 |
| attrs | 4 | 2 | 2 | 45 / 115 / 40 |
| Packaging | 219 | 43 | 13.5 | 172 / 5 / 23 |

The rank improvements on Humanize and Packaging often survived shuffling.
Click tied on every shuffle. The evidence for earlier failure positions
is stronger than the evidence for saving wall time.
See [calculations](robustness.py) and [per-project results](robustness.json).
