# D37 · selective replication on pandas groupby

11084 target items on the D30 panel. Cold figures include 23362.5 ms of source calibration.

Medians in ms. Collected counts include replicas. Preparation includes routing. Worker planning sums concurrent calls. Items and residual refer to the longest process.

| Policy | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | Cold |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 33252 | 0.00 | 1.78 | 55.36 | 1887.70 | 2241.76 | 4149.80 | 27512.31 |
| protocol_beam | 18002 | 4.09 | 6.79 | 43.57 | 1349.85 | 2640.83 | 4013.48 | 27375.99 |
| lpt | 11084 | 1.70 | 2.57 | 6.45 | 2926.76 | 1671.90 | 4630.96 | 27993.47 |
| selective | 18002 | 6.66 | 7.52 | 6.67 | 1331.66 | 2623.17 | 3975.94 | 27338.45 |

Paired warm wall ratios with observed ranges and wins for selective.

* median / selective 1.046× [1.023, 1.148], 7/7 wins.
* protocol_beam / selective 1.011× [1.002, 1.036], 7/7 wins.
* lpt / selective 1.166× [1.153, 1.183], 7/7 wins.

| File | Items | LPT workers | Protocol beam workers | Selective workers |
|:--|--:|:--|:--|:--|
| test_apply.py | 132 | 2 | 1 | 2 |
| test_categorical.py | 2285 | 1 | 2 | 1 |
| test_counting.py | 38 | 2 | 0 | 2 |
| test_cumulative.py | 53 | 2 | 0 | 2 |
| test_filters.py | 28 | 2 | 1 | 2 |
| test_groupby_dropna.py | 6918 | 0 | 0, 1 | 0, 2 |
| test_grouping.py | 87 | 2 | 0 | 2 |
| test_indexing.py | 172 | 2 | 1 | 2 |
| test_missing.py | 25 | 2 | 1 | 2 |
| test_numeric_only.py | 436 | 2 | 1 | 2 |
| test_reductions.py | 839 | 2 | 0 | 0 |
| test_groupby_subclass.py | 71 | 2 | 0 | 2 |
