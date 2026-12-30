# D55 · pandas arrays

5141 target items including 58 skips or expected failures. 5141 exact matches.

Three source jobs took 3687.63 ms. Loading and reconstruction took 3.73 ms. Serial references took 2478.52 and 2275.84 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 15423 | 0.00 | 0.01 | 3.57 | 429.64 | 897.34 | 1334.05 | 1334.05 | 1334.05 |
| bytes | 5141 | 0.45 | 0.92 | 5.37 | 579.45 | 652.66 | 1242.03 | 1242.03 | 1242.03 |
| median | 15423 | 0.00 | 0.95 | 26.88 | 419.56 | 902.96 | 1335.21 | 1338.94 | 5026.57 |
| lpt | 5141 | 0.93 | 1.40 | 5.76 | 440.54 | 617.80 | 1066.22 | 1069.95 | 4757.58 |
| protocol_beam | 5947 | 15.81 | 17.32 | 19.12 | 446.15 | 650.76 | 1129.84 | 1133.57 | 4821.20 |
| selective | 5141 | 4.72 | 5.18 | 5.42 | 443.57 | 614.51 | 1069.98 | 1073.71 | 4761.34 |
| compressed | 5141 | 3.25 | 3.73 | 5.03 | 461.53 | 691.85 | 1168.89 | 1168.89 | 1168.89 |
| blend | 5141 | 3.65 | 4.12 | 5.06 | 508.85 | 639.65 | 1160.65 | 1160.65 | 1160.65 |
| fifo | 15423 | 0.00 | 0.10 | 4.25 | 470.02 | 942.61 | 1425.02 | 1425.02 | 1425.02 |
| reserve_one | 7363 | 1.30 | 2.56 | 9.29 | 405.23 | 669.36 | 1093.67 | 1097.40 | 2328.18 |
| single | 5379 | 3.71 | 4.23 | 4.05 | 704.29 | 774.24 | 1491.04 | 1491.04 | 1491.04 |
| slack | 7165 | 3.75 | 4.26 | 4.89 | 483.26 | 701.03 | 1197.39 | 1197.39 | 1197.39 |

Paired warm ratios, ranges and wins for slack.

* cyclic / slack 1.116× [1.099, 1.123], 7/7 wins.
* bytes / slack 1.039× [1.029, 1.062], 7/7 wins.
* median / slack 1.117× [1.104, 1.136], 7/7 wins.
* lpt / slack 0.893× [0.881, 0.903], 0/7 wins.
* protocol_beam / slack 0.942× [0.936, 0.952], 0/7 wins.
* selective / slack 0.894× [0.885, 0.934], 0/7 wins.
* compressed / slack 0.980× [0.956, 0.990], 0/7 wins.
* blend / slack 0.973× [0.956, 0.975], 0/7 wins.
* fifo / slack 1.186× [1.168, 1.218], 7/7 wins.
* reserve_one / slack 0.918× [0.900, 0.958], 0/7 wins.
* single / slack 1.246× [1.234, 1.256], 7/7 wins.

Reserve_one charges 1230.78 ms of calibration from scratch. Single and slack require no prior timings.

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 8.70 | 32.69 | 3941.73 |
| bytes | 315.78 | 408.94 | 2929.01 |
| median | 15.57 | 27.18 | 3960.92 |
| lpt | 74.37 | 83.23 | 2991.62 |
| protocol_beam | 79.70 | 72.51 | 3170.54 |
| selective | 73.48 | 86.58 | 3019.38 |
| compressed | 294.88 | 516.07 | 2865.66 |
| blend | 352.02 | 517.49 | 2877.10 |
| fifo | 22.83 | 5.46 | 4250.99 |
| reserve_one | 40.48 | 10.76 | 3239.22 |
| single | 495.69 | 741.95 | 2966.51 |
| slack | 130.81 | 188.56 | 3187.42 |

Largest predicted private share across all workers and proxies. Measured share uses the median largest private worker phase sum divided by all phase time within each job. Claims sum worker lock times.

| Method | Shared files | Batches | Claims (ms) | Predicted | Measured |
|:--|:--|--:|--:|--:|--:|
| single | tests/arrays/categorical/test_constructors.py | 15 | 0.18 | 32.24% | 62.44% |
| slack | tests/arrays/categorical/test_constructors.py, tests/arrays/categorical/test_repr.py, tests/arrays/sparse/test_arithmetics.py | 127 | 1.06 | 29.71% | 39.60% |
| reserve_one | tests/arrays/masked/test_arithmetic.py | 139 | 1.05 | 44.79% | 30.73% |
