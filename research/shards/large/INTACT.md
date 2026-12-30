# D35 · is splitting small files worth the cost?

Exploratory repeat on D34. The three most expensive source files were
placed intact but many small files were replicated. Test whether simpler
whole-file placement is enough. Reuse the same serial verification and
earlier release history. Keep every D34 verdict check. No changes to
the upstream suites.

Seven blocks with seed 2060, comparing byte placement, median beam,
whole-file LPT on the median of three per-file protocol sums, and a
whole-file variant of minimax beam. For both whole-file methods add
50 microseconds per collected source item to each file time. Constrain
the latter search to single-worker masks, keeping three observations
and D30 pruning. Charge routing, setup, execution and verification in
job wall. Report history costs separately, with cold and warm wall.
Measure paired ratios, ranges and wins. Require at least four wins and
at least 5% lower median paired warm wall versus every alternative to
recommend the constrained minimax variant. This is a known panel.
