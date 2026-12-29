# D15 · json-c upstream CMake and CTest

One-time configuration 4223.3 ms. Timings in ms.

| Window | Original / size | Size wins | Shuffle / size | Size wins |
|:--|--:|--:|--:|--:|
| Sequence | 1.016 [0.979, 1.156] | 6/7 | 1.018 [1.000, 1.064] | 7/7 |
| Cold | 1.028 [0.976, 1.230] | 5/7 | 1.027 [0.989, 1.105] | 5/7 |
| Warm | 1.015 [0.976, 1.120] | 5/7 | 1.010 [1.003, 1.044] | 7/7 |
| No change | 1.010 [0.879, 1.296] | 4/7 | 1.001 [0.945, 1.491] | 4/7 |
| Source | 1.018 [0.944, 1.160] | 5/7 | 1.018 [0.959, 1.041] | 4/7 |
| Header | 1.027 [0.959, 1.052] | 5/7 | 1.028 [0.968, 1.076] | 5/7 |

Ratios above one favor size order. Brackets span all seven paired blocks.
Graph rewriting is charged once to cold and included in sequence totals.

| Method | Step | Actions | Median build | Median tests | Median total |
|:--|:--|--:|--:|--:|--:|
| original | cold | 25 | 250.57 | 364.66 | 585.91 |
| original | repeat | 0 | 4.86 | 102.93 | 107.25 |
| original | source | 7 | 161.39 | 356.58 | 511.64 |
| original | header | 21 | 206.72 | 352.67 | 566.52 |
| shuffle | cold | 25 | 251.07 | 350.31 | 595.31 |
| shuffle | repeat | 0 | 4.95 | 99.89 | 105.73 |
| shuffle | source | 7 | 148.17 | 354.17 | 510.00 |
| shuffle | header | 21 | 225.24 | 357.81 | 577.32 |
| size | cold | 25 | 223.52 | 359.23 | 583.20 |
| size | repeat | 0 | 4.88 | 96.65 | 101.57 |
| size | source | 7 | 150.15 | 343.87 | 502.70 |
| size | header | 21 | 210.01 | 351.57 | 559.17 |
