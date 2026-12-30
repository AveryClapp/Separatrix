# D87 · online replication on SciPy signal and matrices

4283 items per comparison. All 56 timed comparisons preserved both suites. Loading took 32.35 ms. One prior job per suite cost 4066.15 ms and three each cost 12183.69 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.01 | 3.64 | 1227.44 | 1769.38 | 8761.19 | 2994.74 | 2994.74 | 2994.74 |
| median | 0.73 | 25.56 | 1185.11 | 1796.72 | 8898.64 | 3001.19 | 3033.54 | 15217.23 |
| lpt_one | 1.28 | 5.62 | 1186.61 | 1423.20 | 7817.50 | 2638.07 | 2670.43 | 6736.58 |
| adaptive | 2.52 | 5.39 | 1216.15 | 1425.86 | 7684.17 | 2645.54 | 2677.89 | 6744.04 |
| stream_bytes | 0.51 | 1.08 | 959.12 | 1666.68 | 7929.47 | 2653.05 | 2653.05 | 2653.05 |
| stream_bytes_top | 0.51 | 1.05 | 1203.61 | 1490.84 | 7975.80 | 2695.74 | 2695.74 | 2695.74 |
| eager | 0.57 | 359.27 | 1035.92 | 1698.69 | 8163.23 | 2740.71 | 2740.71 | 2740.71 |
| pilot | 0.56 | 354.74 | 1028.06 | 1710.78 | 8157.33 | 2738.99 | 2738.99 | 2738.99 |

Paired warm ratios and wins for the second method.

* cyclic / pilot 1.099× [1.049, 1.124], 7/7 wins.
* median / pilot 1.093× [1.029, 1.136], 7/7 wins.
* lpt_one / pilot 0.993× [0.910, 1.002], 2/7 wins.
* adaptive / pilot 0.967× [0.939, 1.006], 1/7 wins.
* stream_bytes / pilot 0.962× [0.932, 1.020], 1/7 wins.
* stream_bytes_top / pilot 0.976× [0.956, 1.023], 2/7 wins.
* eager / pilot 1.006× [0.957, 1.037], 5/7 wins.

Median maximum helper wait includes reading the count and is charged in plan.

| Method | Pilot items | Total bytes | Replicate | Wait (ms) |
|:--|--:|--:|:--|--:|
| eager | 133 | 780304 | False | 357.70 |
| pilot | 133 | 780304 | False | 353.15 |

Collection times sum all file collections on the longest-running worker, included in residual.

| Method | File collections | Collection (ms) |
|:--|--:|--:|
| stream_bytes | 43 | 954.83 |
| stream_bytes_top | 45 | 927.57 |
| eager | 43 | 962.68 |
| pilot | 43 | 967.68 |

Fitted overhead was 124 µs per item. Counts include replicas. Spread is median longest minus shortest process time.

| Method | Maximum copies per file | Items collected | Spread (ms) |
|:--|--:|--:|--:|
| cyclic | 3 | 12849 | 170.02 |
| median | 3 | 12849 | 58.31 |
| lpt_one | 1 | 4283 | 61.54 |
| adaptive | 1 | 4283 | 146.15 |
| stream_bytes | 1 | 4283 | 21.80 |
| stream_bytes_top | 3 | 4549 | 39.17 |
| eager | 1 | 4283 | 23.60 |
| pilot | 1 | 4283 | 23.00 |
