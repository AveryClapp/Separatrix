# D86 · online replication on arrays and conversions

16507 items per comparison. All 56 timed comparisons preserved both suites. Loading took 108.08 ms. One prior job per suite cost 3348.31 ms and three each cost 9997.58 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.01 | 3.80 | 1435.86 | 2486.28 | 11667.74 | 3948.15 | 3948.15 | 3948.15 |
| median | 2.88 | 88.16 | 1418.97 | 2465.66 | 11643.60 | 3929.64 | 4037.72 | 14035.30 |
| lpt_one | 4.77 | 6.95 | 1573.44 | 1334.07 | 8444.80 | 2929.33 | 3037.41 | 6385.72 |
| adaptive | 10.60 | 7.72 | 1063.21 | 1836.70 | 8427.88 | 2918.53 | 3026.61 | 6374.92 |
| stream_bytes | 0.84 | 2.74 | 1323.56 | 1811.66 | 8986.11 | 3175.33 | 3175.33 | 3175.33 |
| stream_bytes_top | 0.85 | 2.75 | 1300.63 | 1875.02 | 9147.38 | 3223.48 | 3223.48 | 3223.48 |
| eager | 0.89 | 3.62 | 1268.13 | 1865.48 | 9012.15 | 3161.76 | 3161.76 | 3161.76 |
| pilot | 0.90 | 3.63 | 1267.38 | 1909.06 | 9010.94 | 3197.27 | 3197.27 | 3197.27 |

Paired warm ratios and wins for the second method.

* cyclic / pilot 1.231× [1.199, 1.239], 7/7 wins.
* median / pilot 1.229× [1.219, 1.245], 7/7 wins.
* lpt_one / pilot 0.916× [0.877, 0.929], 0/7 wins.
* adaptive / pilot 0.913× [0.900, 0.922], 0/7 wins.
* stream_bytes / pilot 0.990× [0.975, 1.011], 2/7 wins.
* stream_bytes_top / pilot 1.005× [1.000, 1.018], 6/7 wins.
* eager / pilot 0.991× [0.968, 1.002], 1/7 wins.

Median maximum helper wait includes reading the count and is charged in plan.

| Method | Pilot items | Total bytes | Replicate | Wait (ms) |
|:--|--:|--:|:--|--:|
| eager | 978 | 996708 | False | 0.23 |
| pilot | 978 | 996708 | False | 0.21 |

Collection times sum all file collections on the longest-running worker, included in residual.

| Method | File collections | Collection (ms) |
|:--|--:|--:|
| stream_bytes | 92 | 325.24 |
| stream_bytes_top | 94 | 417.95 |
| eager | 92 | 337.44 |
| pilot | 92 | 324.80 |

Fitted overhead was 0 µs per item. Counts include replicas. Spread is median longest minus shortest process time.

| Method | Maximum copies per file | Items collected | Spread (ms) |
|:--|--:|--:|--:|
| cyclic | 3 | 49521 | 64.54 |
| median | 3 | 49521 | 78.12 |
| lpt_one | 1 | 16507 | 223.36 |
| adaptive | 1 | 16507 | 202.90 |
| stream_bytes | 1 | 16507 | 239.46 |
| stream_bytes_top | 3 | 18463 | 244.98 |
| eager | 1 | 16507 | 260.61 |
| pilot | 1 | 16507 | 277.61 |
