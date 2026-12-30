# D31 · pricing per-item overhead in pandas groupby

Repeat on the same 11084 target IDs. Cold adds 23362.5 ms for profiled policies.

Medians in ms. Collected counts include replicas. Preparation includes routing. Worker planning sums concurrent calls. Items and residual refer to the longest process.

| Policy | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | Cold |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 33252 | 0.00 | 0.01 | 3.65 | 1953.18 | 2190.39 | 4151.10 | 4151.10 |
| beam | 18093 | 4.04 | 6.64 | 43.88 | 1842.30 | 2913.79 | 4781.86 | 28144.37 |
| median | 33252 | 0.00 | 1.77 | 56.42 | 1903.91 | 2234.86 | 4168.97 | 27531.49 |
| protocol_beam | 18002 | 4.04 | 6.73 | 42.09 | 1366.23 | 2660.43 | 4034.06 | 27396.57 |

Paired warm wall ratios with observed ranges and wins for protocol_beam.

* cyclic / protocol_beam 1.029× [1.016, 1.035], 7/7 wins.
* beam / protocol_beam 1.186× [1.180, 1.199], 7/7 wins.
* median / protocol_beam 1.037× [1.021, 1.094], 7/7 wins.

First source observation, protocol duration minus phase sum. The skip column includes expected failures.

| File | Extra ms | Skips | Extra ms on skips | Beam workers | Protocol workers |
|:--|--:|--:|--:|:--|:--|
| test_apply.py | 13.33 | 0 | 0.00 | 2 | 1 |
| test_categorical.py | 1527.83 | 438 | 1371.93 | 2 | 2 |
| test_counting.py | 3.45 | 5 | 0.51 | 0, 2 | 0 |
| test_cumulative.py | 4.54 | 0 | 0.00 | 1, 2 | 0 |
| test_filters.py | 2.50 | 0 | 0.00 | 0 | 1 |
| test_groupby_dropna.py | 630.54 | 332 | 92.71 | 0, 1 | 0, 1 |
| test_grouping.py | 7.63 | 0 | 0.00 | 1 | 0 |
| test_indexing.py | 14.12 | 0 | 0.00 | 0 | 1 |
| test_missing.py | 2.11 | 0 | 0.00 | 1 | 1 |
| test_numeric_only.py | 151.04 | 12 | 116.93 | 2 | 1 |
| test_reductions.py | 67.84 | 177 | 14.28 | 2 | 0 |
| test_groupby_subclass.py | 6.02 | 1 | 0.11 | 1 | 0 |
