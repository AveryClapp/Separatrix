# D30 · pandas groupby release transfer

11084 target items including 965 skips or expected failures, 11084 exact timing matches.

Three source profiles cost 23362.5 ms. Serial target verification took 11507.7 ms.

Medians in ms. Collected counts include replicas. Preparation includes routing. Worker planning sums concurrent calls. Items and residual refer to the longest process.

| Policy | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | Cold |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 33252 | 0.00 | 0.01 | 7.51 | 1932.63 | 2164.57 | 4098.41 | 4098.41 |
| median | 33252 | 0.00 | 1.82 | 59.29 | 1835.66 | 2409.37 | 4271.09 | 27633.60 |
| whole | 11084 | 1.72 | 2.61 | 9.66 | 2938.27 | 1668.47 | 4622.73 | 27985.24 |
| beam | 18093 | 4.05 | 6.79 | 47.01 | 1845.85 | 2912.53 | 4786.08 | 28148.59 |

Paired warm wall ratios with observed ranges and wins for beam.

* cyclic / beam 0.856× [0.854, 0.970], 0/7 wins.
* median / beam 0.891× [0.887, 0.898], 0/7 wins.
* whole / beam 0.964× [0.958, 0.975], 0/7 wins.

| File | Items | Whole workers | Beam workers |
|:--|--:|:--|:--|
| test_apply.py | 132 | 2 | 2 |
| test_categorical.py | 2285 | 1 | 2 |
| test_counting.py | 38 | 2 | 0, 2 |
| test_cumulative.py | 53 | 2 | 1, 2 |
| test_filters.py | 28 | 2 | 0 |
| test_groupby_dropna.py | 6918 | 0 | 0, 1 |
| test_grouping.py | 87 | 2 | 1 |
| test_indexing.py | 172 | 2 | 0 |
| test_missing.py | 25 | 2 | 1 |
| test_numeric_only.py | 436 | 2 | 2 |
| test_reductions.py | 839 | 2 | 2 |
| test_groupby_subclass.py | 71 | 2 | 1 |
