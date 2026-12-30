# D72–73 · worker overhead from the first job

D71 spent 1.92 s outside phases and planning on refine's longest
worker versus 1.07 s with intact LPT. Freeze both runs before
estimating the model. Can worker startup and collection measurements
improve intact placement without a new profiling job?

For each suite take only its first prior three-worker byte job.
Subtract worker planning and summed protocol time from process wall.
Estimate the marginal overhead per collected item from every pair
of workers in the same suite differing by at least 100 items.
Take the median of these slopes across both suites, round to the
nearest microsecond and clamp to [0, 500]. Use 50 µs if no pair
qualifies. The shared intercept cancels within a suite. Imports,
file mix and contention can still confound the estimate. No target
measurements or outcomes inform the policy.

Use first-job protocol sums plus estimated overhead times file
counts, longest files first with manifest and worker ties.
Compare point placement at the fitted coefficient followed by four
best-improvement passes of [D70](DELTA.md) to a robust alternative
starting from the same assignment. For robust use the lower and
upper of the fitted coefficient and 50 µs as endpoints. Minimize
maximum excess above the corresponding average across workers and
endpoints. Affine dependence makes these endpoints sufficient for
intact routes. Keep a fixed 50 µs local-search control. Charge fitting
and search. Fit once per timed job. All three policies keep files
intact. This estimate targets process time outside the protocol,
different from D63's overhead within the protocol.

Use D69's isolated three-worker comparisons and combined manifests,
independent serial references, phase equality, full coverage and live
claim checks. Preserve upstream skips and stop on drift. Use cyclic,
median (individual hybrid), lpt, lpt_one, delta (D71), fixed50,
fitted, robust in that order before shuffling seven blocks. Charge
archive loading on first use and both first source jobs from scratch
except cyclic (no history), median and lpt (three jobs per suite).
Favor robust only with four wins and 5% lower paired median warm wall
against every alternative on each panel. Report process spreads,
coefficients and route changes. No designated failures.

* D72 uses D69's known arrays and windows panel, seed 2097.
* D73 combines D61 extension and D62 containers in that order, seed
  2098. These suites were observed separately. Their pooled target
  is new. Use the same pins, pandas 2.3.2 → 2.3.3, without tuning.

## D72–73 reproduction

Use [D32R's pinned target](SERIES.md). Select slope for D72 or
large for D73. The archive contains the three fresh references and
all timed jobs. Replay also reads the two original source histories.
Median means individual hybrid and delta means incremental refine.
The first use column includes loading the full archives for all
history policies. Cyclic uses neither. Serial reference jobs are
experimental controls. Process spread includes worker startup.

```sh
panel=slope
build/series-2.3.3/bin/python -m research.shards.large.combined "$panel" "build/$panel.json"
python3 -m research.shards.large.combined_report "$panel" "build/$panel.json"
python3 -m research.shards.large.combined_report "$panel" | diff - "research/shards/large/COMBINED_$(echo "$panel" | tr a-z A-Z).md"
```
