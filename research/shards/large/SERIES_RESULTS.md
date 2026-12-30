# D32R · pandas Series holdout

2848 target items including 459 skips or expected failures, 2848 exact timing matches.

Three source profiles cost 9831.5 ms. Serial target verification took 5373.1 ms.

Medians in ms. Collected counts include replicas. Preparation includes routing. Worker planning sums concurrent calls. Items and residual refer to the longest process.

| Policy | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | Cold |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 8544 | 0.00 | 0.01 | 44.31 | 400.37 | 1138.90 | 1567.08 | 1567.08 |
| bytes | 2848 | 0.24 | 0.49 | 5.12 | 391.67 | 1054.78 | 1450.52 | 1450.52 |
| median | 8544 | 0.00 | 0.62 | 58.55 | 300.10 | 1222.85 | 1550.51 | 11382.05 |
| point | 3040 | 4.12 | 5.02 | 12.58 | 255.73 | 1105.38 | 1369.40 | 11200.93 |
| protocol_beam | 3156 | 4.81 | 5.71 | 13.37 | 244.35 | 1135.67 | 1394.83 | 11226.36 |

Paired warm wall ratios with observed ranges and wins for protocol_beam.

* cyclic / protocol_beam 1.121× [1.106, 1.143], 7/7 wins.
* bytes / protocol_beam 1.043× [1.022, 1.065], 7/7 wins.
* median / protocol_beam 1.110× [1.099, 1.123], 7/7 wins.
* point / protocol_beam 0.982× [0.975, 1.002], 1/7 wins.

| File | Items | Bytes workers | Point workers | Protocol beam workers |
|:--|--:|:--|:--|:--|
| test_align.py | 116 | 1 | 0 | 2 |
| test_astype.py | 172 | 2 | 2 | 2 |
| test_clip.py | 71 | 1 | 1 | 1, 2 |
| test_compare.py | 12 | 2 | 0, 2 | 0 |
| test_convert_dtypes.py | 778 | 0 | 1 | 1 |
| test_describe.py | 54 | 2 | 2 | 0, 1 |
| test_diff.py | 7 | 2 | 1 | 2 |
| test_drop.py | 29 | 0 | 0 | 1, 2 |
| test_dropna.py | 11 | 0 | 0, 2 | 1 |
| test_fillna.py | 154 | 0 | 2 | 2 |
| test_interpolate.py | 218 | 1 | 2 | 2 |
| test_isin.py | 41 | 2 | 2 | 0 |
| test_map.py | 103 | 0 | 1 | 1 |
| test_nlargest.py | 65 | 1 | 0, 2 | 0, 2 |
| test_quantile.py | 40 | 0 | 0 | 0, 2 |
| test_rank.py | 778 | 1 | 0 | 0 |
| test_reindex.py | 35 | 1 | 2 | 0, 2 |
| test_replace.py | 104 | 2 | 0, 1 | 1 |
| test_sort_index.py | 46 | 2 | 1 | 1 |
| test_sort_values.py | 14 | 0 | 1 | 0, 2 |
