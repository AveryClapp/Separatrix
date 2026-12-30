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

## D72 result

[All 56 jobs](COMBINED_SLOPE.md) preserved 15,853 items including
182 skips or expected failures. The first worker profiles implied
16 µs per item. Robust changed 52 file assignments relative to
one-profile LPT, cutting median worker spread from 170 to 139 ms.

Robust beat warm individual hybrid in six blocks at 1.172× and
incremental refine in six at 1.012×. It lost four blocks to
one-profile LPT and five to fitted. The criterion failed.
One-profile LPT had the best warm median at 4.395 s versus
4.436 s for robust. Cyclic won from scratch at 5.142 s.
Robust needed 6.190 s of prior execution and 99 ms to load the
archives. Reducing the worker spread did not pay for itself here.

## D73R collection amendment

D73 aborted before any timed comparisons. The separate serial jobs
exactly matched D61 and D62. The pooled serial job collected 32,839
items versus 32,838 separately. Importing pandas.tests.extension.decimal.array
registers DecimalDtype. The frame setitem test enumerates the registry
at collection, adding test_setitem_with_ea_name[decimal]. File
assignment can therefore change coverage even when tests are never
explicitly filtered.

Keep all original IDs in order with every historical verdict. Require
the additional decimal item at the observed location immediately
before the UTC parameter and require all three phases to pass. Keep
the combined serial reference unmodified. For every pooled parallel
worker load the upstream decimal registration before collection and
charge its cost. Do not add a timing sample for the new ID. If any
other ID or phase changes, abort. Use fresh serial controls and a new
output path. Keep the parameters and comparisons fixed. This is an
explicit suite-specific import dependency.

## D73R result

[All 56 comparisons](COMBINED_LARGE.md) preserved 32,839 items,
including the additional decimal parameter and 5,574 skips or
expected failures. The rate estimate was 46 µs per item. Robust
changed 30 of 67 file assignments from one-profile LPT. It won
all seven blocks against individual hybrid at 1.171× and five
against one-profile LPT at 1.018×. Median preparation took 7.76 ms.

Robust had the lowest warm median at 10.773 s versus 12.496 s
for individual hybrid. In paired comparisons it lost four blocks
to both three-profile LPT and fixed50. The adoption criterion failed.
Cyclic won from scratch at 12.885 s versus 22.909 s for robust
including 11.916 s of prior execution and 220 ms of loading.
Combining suites required a specific import here. A general-purpose
runner would need to check collection equivalence before relying
on this placement.
