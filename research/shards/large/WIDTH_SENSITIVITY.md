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
