# D61 · pandas extension arrays

18035 target items including 4921 skips or expected failures. 18031 exact matches.

Three source jobs took 24266.93 ms. Loading and reconstruction took 14.58 ms. Serial references took 16230.28 and 16603.95 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 54105 | 0.00 | 0.01 | 4.79 | 2362.73 | 5735.83 | 8099.55 | 8099.55 | 8099.55 |
| bytes | 18035 | 0.24 | 1.62 | 8.81 | 3288.72 | 5766.84 | 9124.21 | 9124.21 | 9124.21 |
| median | 54105 | 0.00 | 3.30 | 102.30 | 2470.18 | 5508.65 | 8048.77 | 8063.36 | 32330.29 |
| lpt | 18035 | 2.84 | 4.29 | 8.11 | 2083.72 | 5173.14 | 7299.72 | 7314.30 | 31581.23 |
| protocol_beam | 22270 | 5.95 | 10.80 | 66.59 | 1829.29 | 5476.93 | 7383.12 | 7397.70 | 31664.63 |
| selective | 19245 | 11.93 | 13.28 | 9.06 | 1917.16 | 5327.17 | 7278.11 | 7292.69 | 31559.62 |
| reserve_one | 19193 | 4.21 | 8.35 | 19.75 | 2452.91 | 4792.88 | 7282.64 | 7297.22 | 15170.80 |
| slack | 21547 | 1.30 | 2.77 | 7.91 | 3641.01 | 4583.04 | 8267.31 | 8267.31 | 8267.31 |
| budget | 19193 | 8.90 | 10.34 | 6.02 | 3031.23 | 5579.55 | 8693.79 | 8693.79 | 8693.79 |
| count | 18035 | 0.31 | 1.69 | 8.24 | 2830.08 | 7367.63 | 10214.20 | 10214.20 | 11077.76 |
| mixed | 18035 | 0.33 | 1.71 | 8.38 | 2307.96 | 6620.40 | 8980.87 | 8980.87 | 9844.42 |
| largest | 31389 | 0.34 | 1.79 | 27.75 | 2094.97 | 6249.68 | 8362.58 | 8362.58 | 9226.13 |
| hedge | 31389 | 0.42 | 1.96 | 30.25 | 2084.24 | 6265.89 | 8396.09 | 8396.09 | 9259.65 |

Paired warm ratios, ranges and wins for hedge.

* cyclic / hedge 0.975× [0.825, 1.125], 1/7 wins.
* bytes / hedge 1.084× [0.923, 1.100], 6/7 wins.
* median / hedge 0.967× [0.947, 1.105], 2/7 wins.
* lpt / hedge 0.864× [0.747, 1.186], 1/7 wins.
* protocol_beam / hedge 0.882× [0.743, 0.907], 0/7 wins.
* selective / hedge 0.864× [0.733, 0.933], 0/7 wins.
* reserve_one / hedge 0.865× [0.733, 1.061], 1/7 wins.
* slack / hedge 0.988× [0.959, 1.239], 2/7 wins.
* budget / hedge 1.020× [0.876, 1.301], 6/7 wins.
* count / hedge 1.217× [1.072, 1.258], 7/7 wins.
* mixed / hedge 1.066× [0.925, 1.185], 6/7 wins.
* largest / hedge 1.008× [0.844, 1.157], 4/7 wins.

Collection took 861.92 ms, 863.55 ms with counting and publication. Count, mixed, largest and hedge pay this from scratch and read the manifest on every job. 1 of 14 file counts changed.

Prior elapsed times summed across workers in ms. Medians over three jobs. Outside phases is protocol minus setup, call and teardown.

| Prior outcome | Items | Phases | Protocol | Outside phases |
|:--|--:|--:|--:|--:|
| Skip or expected failure | 4919 | 747.67 | 10088.39 | 9340.71 |
| Other | 13112 | 5681.33 | 7023.30 | 1341.97 |

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 95.97 | 281.95 | 23908.96 |
| bytes | 1815.22 | 4917.99 | 19713.37 |
| median | 183.99 | 190.64 | 23874.47 |
| lpt | 879.98 | 480.19 | 20849.37 |
| protocol_beam | 1137.69 | 324.00 | 21425.34 |
| selective | 1071.01 | 200.91 | 21462.88 |
| reserve_one | 1452.83 | 197.06 | 21540.77 |
| slack | 2331.32 | 1934.11 | 20849.03 |
| budget | 1132.52 | 2636.03 | 20798.37 |
| count | 1349.12 | 6100.36 | 19120.77 |
| mixed | 1332.50 | 4133.02 | 20043.60 |
| largest | 722.64 | 1885.91 | 21444.79 |
| hedge | 738.65 | 1886.13 | 21456.27 |

Shared items and summed median worker claim time per job.

| Method | Shared files | Prior | Target | Claims (ms) |
|:--|:--|--:|--:|--:|
| reserve_one | tests/extension/json/test_json.py | 579 | 579 | 2.02 |
| slack | tests/extension/json/test_json.py, tests/extension/test_sparse.py | 1756 | 1756 | 3.56 |
| budget | tests/extension/json/test_json.py | 579 | 579 | 2.48 |
| largest | tests/extension/test_masked.py | 6677 | 6677 | 9.02 |
| hedge | tests/extension/test_masked.py | 6677 | 6677 | 8.18 |
