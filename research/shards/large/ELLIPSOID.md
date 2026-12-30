# D41 · single-run uncertainty on pandas indexes

Freeze before measuring new index suites. D40's fastest warm policy
used three prior jobs, an expensive choice for short histories.
Test a single observation with correlated slowdown within each file.
Use the D32R environments (pandas 2.3.2 → 2.3.3), D34 byte-sharded
training, three workers, D40 timing boundaries and verification rules.
Use tests/indexes/FOLDER/test_NAME.py in the following order.

* multi — analytics astype compat constructors conversion copy drop
  duplicates equivalence formats get_level_values get_set indexing
  integrity isin join lexsort missing monotonic names partial_indexing
  reindex reshape setops sorting take
* datetimes — arithmetic constructors date_range datetime formats
  freq_attr indexing iter join npfuncs ops partial_slicing reindex
  scalar_compat setops timezones
* period — constructors formats freq_attr indexing join monotonic
  partial_slicing period period_range resolution scalar_compat
  searchsorted setops tools
* timedeltas — arithmetic constructors delete formats freq_attr indexing
  join ops scalar_compat searchsorted setops timedelta timedelta_range

For each file let t be total protocol duration in the first historical
job. Assume a relative perturbation per file with Euclidean norm across
files at most 0.25. By Cauchy–Schwarz the exact worst load for a worker
is the sum of its t values plus 0.25 times their Euclidean norm, plus
50 µs per collected item. Equality uses a perturbation proportional
to the worker's vector. This is a stress budget, not a confidence bound.
Round the penalty down to whole microseconds. Greedily order whole
files by descending standalone bound, then assign each by lowest
resulting worker bound. Break ties by manifest then worker order.

Run D36's six controls in their standard order, then D40 ungrouped
robust, first (zero radius), ellipsoid (0.25). Shuffle each of seven
blocks from that order with seed 2066. Charge full history loading and
reconstruction on first use, only the first calibration job from scratch
for first and ellipsoid. Require four wins and 5% lower paired median
warm wall against each control for adoption. Also compare robust against
individual hybrid and LPT. No failure is designated for these pinned
releases. Reject unexpected verdicts. Keep all upstream skips.
