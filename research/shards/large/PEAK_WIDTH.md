# D194 · How many workers should share the largest file?

[All 28 jobs](PEAK_WIDTH_POOLED.md) matched 34,671 verdicts.
The model chose two workers on the 12,871-case datetime64 file.
The median worker gap fell from 3.74 s with one copy to 134 ms.
Adaptive saved 16.99% paired warm versus hybrid in five blocks
and 14.46% versus whole in six. Calibration cut the hybrid margin
to 3.86% from scratch. Three stripes did better, beating adaptive
in six blocks with a 65 ms median gap. The model assigned a large
penalty to the third copy. Observed median summed collection was
actually 73 ms lower with three copies than with two. The high
collection scenario deserves scrutiny. D190 and D194 hybrid
medians differ by 1.42 s, so use within-block comparisons only.

## Model and protocol

In D190 the same pandas file finished last in every whole-file
queue. In the three earlier profiles it consumed nearly half the
protocol time. Odd and even test positions had similar total
costs. We fixed the following protocol before timing.

Keep D187 peak order. For each historical profile use actual
protocol sums for the leader's index residues at widths 1, 2,
3. Use 50 and 500 microseconds per test as two possible file
collection charges. Each stripe pays for whole-file collection.
Let T be total work with one copy, H the leader's collection
cost, and L the largest of the heaviest stripe plus H and the
largest other file including its own collection. Minimize the
maximum over six scenarios of

    max(3L, T + (width - 1)H) / T

with ties favoring fewer copies. This minimizes a normalized
lower bound within a simple model. Actual elapsed time also
depends on process launch, cross-release drift, test interactions
and idle gaps. Use ordinary live claims after each stripe.
D104 and elastic use a single scout profile. Here the goal is
to adapt width with the same three histories already charged to
hybrid, with no extra scout.

Run seven shuffled blocks on D190 with seed 10194. Compare
individual hybrid, whole-file peak, peak with three stripes
and adaptive width. Require four wins and 5% paired median
warm savings against hybrid and whole, plus four wins and
2% against three. Keep the same exact ledgers and calibration
charges. Count planning, collection, phase and process times,
scratch, worker gap and all clock warnings. Report all misses.

## Reproduction

Use the [D190 environment and history](FRONTIER.md). Run with
a fresh output path. Omit the JSON argument on the second line
for offline replay of the included archive.

```sh
build/series-2.3.3/bin/python -m research.shards.large.peak_width build/d194.json
python3 -m research.shards.large.peak_width_report pooled build/d194.json
```

The online plan uses exact fractions and evaluates each source
profile separately. The audit reconstructs peak dispatch order,
the chosen width and every worker's item list from the claim log.
The unit test includes an alternating heavy and light profile
that makes the two-way split much worse than an even division.

## Interrupted SciPy follow-up

D195 stopped before completing its seven blocks. There is no
D195 result or archive. The commands below describe the original
protocol for a fresh run. The D193 holdout result stands.

The protocol was fixed before inspecting D194 results. It uses
the same four policies and thresholds on the [D193 optimization
suite](FRONTIER.md) with seed 10195. Use the D193 target
environment, prior profiles and target ledger unchanged.

```sh
build/family-1.17.0/bin/python -m research.shards.large.peak_width build/d195.json optimize
python3 -m research.shards.large.peak_width_report optimize build/d195.json
```
