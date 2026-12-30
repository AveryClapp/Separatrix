# D81 · file dispatch on SciPy signal and matrices

4283 items per comparison. All 56 timed comparisons preserved both suites. Loading took 34.15 ms. One prior job per suite cost 4066.15 ms and three each cost 12183.69 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.01 | 3.57 | 1224.56 | 1762.05 | 8737.88 | 2990.86 | 2990.86 | 2990.86 |
| bytes | 0.74 | 5.55 | 1675.21 | 1414.84 | 7458.07 | 3112.07 | 3112.07 | 3112.07 |
| median | 0.75 | 25.53 | 1184.69 | 1781.96 | 8857.95 | 2983.54 | 3017.69 | 15201.38 |
| lpt_one | 1.26 | 5.55 | 1179.95 | 1418.30 | 7701.62 | 2605.00 | 2639.15 | 6705.30 |
| delta | 5.07 | 6.93 | 1199.10 | 1397.80 | 7775.51 | 2610.33 | 2644.48 | 6710.63 |
| adaptive | 2.43 | 5.87 | 1227.37 | 1426.09 | 7701.99 | 2663.29 | 2697.44 | 6763.59 |
| stream_bytes | 0.51 | 1.06 | 957.10 | 1700.52 | 7925.32 | 2655.01 | 2655.01 | 2655.01 |
| stream_bytes_top | 0.52 | 1.05 | 1158.35 | 1606.46 | 7965.76 | 2669.26 | 2669.26 | 2669.26 |

Paired warm ratios and wins for the second method.

* cyclic / stream_bytes 1.133× [1.093, 1.160], 7/7 wins.
* bytes / stream_bytes 1.174× [1.159, 1.188], 7/7 wins.
* median / stream_bytes 1.130× [1.082, 1.144], 7/7 wins.
* lpt_one / stream_bytes 0.987× [0.962, 1.031], 1/7 wins.
* delta / stream_bytes 0.989× [0.971, 1.053], 2/7 wins.
* adaptive / stream_bytes 1.000× [0.994, 1.011], 3/7 wins.
* stream_bytes_top / stream_bytes 1.011× [0.990, 1.071], 5/7 wins.

Collection times sum all file collections on the longest-running worker, included in residual.

| Method | File collections | Collection (ms) |
|:--|--:|--:|
| stream_bytes | 43 | 965.24 |
| stream_bytes_top | 45 | 913.76 |

Fitted overhead was 124 µs per item. Counts include replicas. Spread is median longest minus shortest process time.

| Method | Maximum copies per file | Items collected | Spread (ms) |
|:--|--:|--:|--:|
| cyclic | 3 | 12849 | 179.09 |
| bytes | 1 | 4283 | 1047.49 |
| median | 3 | 12849 | 66.27 |
| lpt_one | 1 | 4283 | 71.33 |
| delta | 3 | 4293 | 18.24 |
| adaptive | 1 | 4283 | 156.37 |
| stream_bytes | 1 | 4283 | 23.38 |
| stream_bytes_top | 3 | 4549 | 27.23 |
