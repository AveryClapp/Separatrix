# D59R · pandas time series and temporal arrays

6629 target items including 16 skips or expected failures. 6629 exact matches.

Three source jobs took 7469.22 ms. Loading and reconstruction took 4.71 ms. Serial references took 3229.79 and 3427.66 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 19887 | 0.00 | 0.01 | 4.04 | 1107.07 | 927.71 | 2040.73 | 2040.73 | 2040.73 |
| bytes | 6629 | 0.40 | 1.00 | 5.83 | 1775.90 | 915.63 | 2706.51 | 2706.51 | 2706.51 |
| median | 19887 | 0.00 | 1.24 | 37.93 | 902.26 | 982.53 | 1912.02 | 1916.74 | 9385.95 |
| lpt | 6629 | 1.12 | 1.73 | 6.79 | 1150.13 | 458.36 | 1664.42 | 1669.13 | 9138.35 |
| protocol_beam | 6952 | 14.48 | 16.68 | 24.03 | 761.89 | 838.12 | 1632.58 | 1637.30 | 9106.51 |
| selective | 6671 | 5.13 | 5.81 | 6.58 | 1142.77 | 430.06 | 1592.72 | 1597.43 | 9066.65 |
| compressed | 6629 | 2.80 | 3.40 | 6.49 | 1556.58 | 781.04 | 2358.88 | 2358.88 | 2358.88 |
| blend | 6629 | 3.17 | 3.77 | 5.89 | 1304.44 | 575.09 | 1888.58 | 1888.58 | 1888.58 |
| fifo | 19887 | 0.00 | 0.10 | 4.73 | 1142.68 | 917.02 | 2093.12 | 2093.12 | 2093.12 |
| reserve_one | 6769 | 1.77 | 3.54 | 9.68 | 863.17 | 757.85 | 1633.99 | 1638.70 | 4106.36 |
| single | 6817 | 3.17 | 3.80 | 4.84 | 1343.46 | 605.50 | 1974.00 | 1974.00 | 1974.00 |
| slack | 14717 | 3.21 | 3.85 | 8.14 | 1189.59 | 610.79 | 1816.30 | 1816.30 | 1816.30 |
| priced | 12203 | 3.29 | 3.94 | 7.18 | 1332.52 | 602.24 | 1951.34 | 1951.34 | 1951.34 |
| expanded | 6629 | 32.45 | 33.08 | 6.13 | 1335.17 | 633.20 | 2019.33 | 2019.33 | 2019.33 |
| budget | 14717 | 29.52 | 30.17 | 7.33 | 1226.44 | 519.89 | 1783.24 | 1783.24 | 1783.24 |

Paired warm ratios, ranges and wins for budget.

* cyclic / budget 1.122× [0.960, 1.480], 6/7 wins.
* bytes / budget 1.470× [1.165, 1.639], 7/7 wins.
* median / budget 1.054× [0.849, 1.098], 5/7 wins.
* lpt / budget 0.878× [0.699, 0.952], 0/7 wins.
* protocol_beam / budget 0.879× [0.717, 0.925], 0/7 wins.
* selective / budget 0.880× [0.749, 1.381], 1/7 wins.
* compressed / budget 1.282× [0.989, 1.396], 6/7 wins.
* blend / budget 1.028× [0.804, 1.200], 5/7 wins.
* fifo / budget 1.130× [0.985, 1.192], 6/7 wins.
* reserve_one / budget 0.880× [0.861, 0.991], 0/7 wins.
* single / budget 1.077× [0.910, 1.171], 5/7 wins.
* slack / budget 0.972× [0.774, 1.045], 1/7 wins.
* priced / budget 1.070× [0.828, 1.206], 6/7 wins.
* expanded / budget 1.076× [0.848, 1.202], 5/7 wins.

Reserve_one charges 2467.66 ms of calibration from scratch. Single and slack require no prior timings.

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 369.12 | 302.55 | 5481.51 |
| bytes | 1645.54 | 2108.61 | 4342.35 |
| median | 51.54 | 13.64 | 5675.46 |
| lpt | 442.19 | 59.12 | 4870.06 |
| protocol_beam | 433.84 | 32.49 | 4771.05 |
| selective | 455.11 | 91.52 | 4580.51 |
| compressed | 1174.26 | 1426.21 | 4293.84 |
| blend | 1053.76 | 1065.97 | 4286.63 |
| fifo | 325.82 | 199.63 | 5840.02 |
| reserve_one | 24.33 | 23.71 | 4833.02 |
| single | 1157.80 | 1263.35 | 4366.28 |
| slack | 413.33 | 133.89 | 5159.77 |
| priced | 689.47 | 433.02 | 5018.68 |
| expanded | 1140.21 | 1225.83 | 4355.22 |
| budget | 517.83 | 108.56 | 5019.93 |

Budget shared 332/1267 estimated items (26.20%) and 4044/6629 actual items (61.00%).

Largest predicted private share across all workers and proxies. Measured share uses the median largest private worker phase sum divided by all phase time within each job. Claims sum worker lock times.

| Method | Shared files | Batches | Claims (ms) | Predicted | Measured |
|:--|:--|--:|--:|--:|--:|
| single | tests/tseries/offsets/test_business_hour.py | 12 | 0.16 | 37.62% | 58.22% |
| slack | tests/tseries/offsets/test_business_hour.py, tests/tseries/offsets/test_offsets.py, tests/tseries/frequencies/test_inference.py | 506 | 4.28 | 29.85% | 43.33% |
| priced | tests/tseries/offsets/test_business_hour.py, tests/tseries/offsets/test_offsets.py | 349 | 3.04 | 32.80% | 49.97% |
| expanded | none | 0 | 0.00 | 40.48% | 56.04% |
| budget | tests/tseries/frequencies/test_inference.py, tests/tseries/offsets/test_offsets.py, tests/tseries/offsets/test_business_hour.py | 506 | 4.03 | 27.98% | 45.82% |
| reserve_one | tests/tslibs/test_conversion.py | 21 | 0.35 | 46.70% | 24.29% |
