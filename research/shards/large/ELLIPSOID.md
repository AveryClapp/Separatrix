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

## Results

[All 63 target jobs](ELLIPSOID_RESULTS.md) reproduced the reference.
The 3,140 IDs matched exactly, with 12 skips or expected failures.
The single-observation bound beat individual hybrid in seven blocks,
a 1.221× paired median speedup. It lost six blocks to its zero-radius
control. Changing worker IDs for 35 of 69 files yielded no clear benefit.
D40 robust also beat hybrid seven times but lost six blocks to LPT.
The uncertainty terms failed to justify adoption on this panel.

One prior job cost 1.77 s versus 5.30 s for three. The zero-radius rule
took a median 1.80 s warm and would repay its calibration in five target
runs versus bytes at constant median paired savings. Bytes won from
scratch at 2.16 s. These projections assume reuse of the loaded profile.

Hybrid collected 9,420 entries across workers. Its longest worker spent
a median 1.52 s outside item phases and planning. The zero-radius rule
collected 3,140 and reduced this residual to 1.01 s. This measure
includes process startup, collection and pytest overhead. It cannot
attribute the difference to collection alone. All results are local.

## Reproduction

Use [D32R's pinned environments](SERIES.md) and a fresh output path.
The first command collects the historical jobs. The final command
replays the archived results offline.

```sh
build/series-2.3.2/bin/python -m research.shards.large.ellipsoid build/index-local
build/series-2.3.3/bin/python -m research.shards.large.ellipsoid build/index-local
python3 -m research.shards.large.ellipsoid_report build/index-local
python3 -m research.shards.large.ellipsoid_report | diff - research/shards/large/ELLIPSOID_RESULTS.md
```
