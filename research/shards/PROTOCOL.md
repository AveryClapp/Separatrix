# D17 · setup-aware sharding

Freeze before profiling. Use the four pinned D3 component contracts. The
outcomes are already known from D3. This is a new workload and endpoint,
not an independent project holdout or a measurement of a hosted provider.
Treat the four suites as one constructed job with three identical local
workers. Each suite contributes three consecutive nearly equal-count
chunks in collection order, for twelve assignable items. Execute exactly
one fresh pytest process per active (worker, suite) pair with full collection
and selected items in original order. A worker runs its suites serially in
manifest order. Never stop after failure.

Profile each parent three times in serial. Use medians of per-chunk summed
setup, call and teardown report durations. Estimate each suite's fixed
startup, collection, dispatch and shutdown cost by the median residual
between whole-process elapsed and summed reported durations. Use integer
microseconds. No target outcomes or durations enter the plans.

Compare descending duration list scheduling (LPT), greedy placement of
chunks minimizing the receiving worker's load including setup, whole-suite
LPT by total time, and exact minimization of predicted maximum load with
one setup per active pair. Report search bounds and never label a truncated
search exact. All policies receive the same prior measurements.

Use seven blocks for the four introducing versions together and seven
for all four repairs. Shuffle the four methods within each block from one
seed-2042 generator. Check full item identity, no omission or duplication,
exact expected failed call IDs, successful setup/teardown and resolved module
paths. Record planning through last worker completion, per-process timing
and predicted load. Exclude independent comparison, checkout and dependency
installation. Report profile cost separately. Primary comparison is median
paired whole-suite / exact wall ratio per panel. Require a strict majority
of wins and median above one in each panel. Report both weaker baselines,
ranges and startup counts regardless of the outcome. No extrapolation to
Blacksmith's internal algorithms, hardware or billing.
