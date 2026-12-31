# D166 · can setup uncertainty ever change the width here?

All 28 D162–165 width choices coincided with fixed setup. Before
constructing a new release trial, screen every panel obtained by
omitting exactly one file. Keep all other files, including those
that were small or expensive. Use only source scout observations
for selection. Hold observations fixed when removing a file.
Recompute the leader and both widths on each reduced profile.

Count a panel as informative if at least five of seven scouts
give different widths with minimax and fixed setup. Among these
nominate the largest by source case count, breaking ties by
panel name then removed path. Otherwise nominate none. Report
the full distribution of disagreement counts, including zeros.
This is an exploratory sensitivity analysis. The observations
come from larger suites, collection times can depend on order,
and the subsets overlap. A nomination requires new source and
target measurements with a separate reference before comparing
wall times. Never omit a test from a requested CI run on the
basis of this diagnostic.

## D167 · new timing on the selected SciPy subset

[One subset qualified](WIDTH_SENSITIVITY_RESULTS.md). Run the
remaining eleven files as a separate benchmark on 1.16.0 and
1.17.0. Use ordinary installed bytecode, three workers, a new
serial reference per release checked against the corresponding
D165 subset, three new byte-routed calibration jobs and seven
new recorded scouts. Cross median hybrid, single, fixed setup
with variable width, and elastic. Shuffle within blocks with
seed 10167. Include profile reads, writes, planning and process
costs. Require five width changes against fixed and at least
four wins with 2% paired median savings against both live controls
and 5% against hybrid. Report all misses. This is a selected
stress case on previously observed releases.

## Result

[The fresh trial](WIDTH_TRIAL.md) missed its criterion. Fixed
and elastic differed on six projected scouts but on zero fresh
ones. The same file led throughout. Its median modeled share
fell from 34.36% to 32.71%, below the one-third threshold at
which any extra collection worsens the fixed model's average
bound. The original scouts used a different cache protocol and
a larger collection. This comparison cannot identify why the
share shifted.

Elastic saved 12.49% against individual hybrid. It saved 4.24%
against fixed despite identical width and order. That comparison
cannot demonstrate a benefit from different decisions. Fresh
source measurements matter when a split is near its threshold.
The target runner checks all IDs and phases against the projected
reference before returning timings. As in D165, it retains only
timings for successful comparisons. No failures were expected.

## Reproduction

Use the D165 environments. The first command regenerates the
screen from the archived trials. Supply a new directory to
measure both releases. The last command also works without a
path to audit the archived D167 result.

```sh
python3 -m research.shards.large.width_sensitivity
build/family-1.16.0/bin/python -m research.shards.large.width_trial build/d167 source
build/family-1.17.0/bin/python -m research.shards.large.width_trial build/d167 target
python3 -m research.shards.large.width_report build/d167
```
