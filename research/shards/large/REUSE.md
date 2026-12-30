# D27 · learn from completed parallel jobs

Before installing the next release, freeze a forward test on SciPy
1.16.1 with NumPy 2.3.1. Keep D26 files, seeds, worker count, verification
and thread limits. Reconstruct prior durations in collection order from
the first three cyclic SciPy 1.16.0 jobs archived by D26. They already
executed all items and recorded phase sums. Do not use D26 serial
profiles or any target duration. Assume existing parallel jobs, with
no new training runs. Record the full time of those jobs separately
and the cost of rebuilding profile vectors. Include archive loading and
reconstruction in a conservative first-use figure for profiled policies.

Shuffle seven blocks with seed 2052. Compare cyclic, hybrid using only
the first prior job, hybrid with medians of three jobs, and scenario
energy with the same three phase-sum observations as median hybrid.
All profiled arms use D26 aliases, per-sample median fallback and fresh
profile publication. Use zero fixed setup in the hybrid planner because
all workers open one suite and setup is identical in the model. No
prior process wall is attributed to any single item. Report paired
warm ratios, ranges and wins. Require four wins and 5% lower paired
median wall against three-job hybrid and cyclic to recommend scenario.
Treat prior jobs as sunk only when users already have those records.
This is a new patch release of previously seen components. There is
no historical failure oracle. Reject any unexpected failure.
