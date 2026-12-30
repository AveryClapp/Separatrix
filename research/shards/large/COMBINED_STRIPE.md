# D76 · pandas arithmetic and time

29934 items per comparison. All 63 timed comparisons preserved both suites. Loading took 205.74 ms. One prior job per suite cost 12140.38 ms and three each cost 36580.01 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.01 | 5.43 | 5256.40 | 3479.22 | 25579.43 | 8760.21 | 8760.21 | 8760.21 |
| median | 6.06 | 174.16 | 5217.20 | 3514.29 | 25873.47 | 8833.79 | 9039.53 | 45619.53 |
| lpt | 7.80 | 9.90 | 7558.55 | 1982.23 | 19384.17 | 9619.18 | 9824.92 | 46404.93 |
| lpt_one | 9.16 | 9.40 | 7684.12 | 1987.29 | 20450.18 | 9759.83 | 9965.57 | 22105.95 |
| delta | 30.27 | 55.87 | 4852.16 | 2842.39 | 23057.89 | 7849.27 | 8055.01 | 20195.39 |
| robust | 6.86 | 9.74 | 7640.18 | 1974.25 | 20353.23 | 9715.00 | 9920.74 | 22061.12 |
| one | 7.01 | 9.75 | 7623.88 | 1974.54 | 20268.28 | 9646.16 | 9851.90 | 21992.28 |
| three | 9.07 | 13.76 | 4754.90 | 2634.71 | 21961.10 | 7463.33 | 7669.08 | 19809.45 |
| adaptive | 11.92 | 11.95 | 4457.54 | 2932.22 | 21585.67 | 7469.33 | 7675.07 | 19815.45 |

Paired warm ratios and wins for the second method.

* cyclic / adaptive 1.177× [1.167, 1.216], 7/7 wins.
* median / adaptive 1.187× [1.175, 1.203], 7/7 wins.
* lpt / adaptive 1.294× [1.266, 1.330], 7/7 wins.
* lpt_one / adaptive 1.296× [1.286, 1.315], 7/7 wins.
* delta / adaptive 1.052× [1.033, 1.155], 7/7 wins.
* robust / adaptive 1.306× [1.280, 1.344], 7/7 wins.
* one / adaptive 1.295× [1.276, 1.318], 7/7 wins.
* three / adaptive 1.006× [0.986, 1.032], 4/7 wins.

Fitted overhead was 30 µs per item. Counts include replicas. Spread is median longest minus shortest process time.

| Method | Maximum copies per file | Items collected | Spread (ms) |
|:--|--:|--:|--:|
| cyclic | 3 | 89802 | 506.53 |
| median | 3 | 89802 | 299.50 |
| lpt | 1 | 29934 | 4604.16 |
| lpt_one | 1 | 29934 | 4705.55 |
| delta | 3 | 55676 | 111.24 |
| robust | 1 | 29934 | 4831.37 |
| one | 1 | 29934 | 4823.78 |
| three | 3 | 55676 | 196.73 |
| adaptive | 2 | 42805 | 426.72 |
