# D47 · SciPy 1.15.2 → 1.16.0 joint assignment

2045 target items including 17 skips or expected failures. 1872 exact matches.

Three source jobs took 15031.12 ms. Loading and reconstruction took 1.50 ms. Serial references took 14477.31 and 11877.08 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 6135 | 0.00 | 0.01 | 3.39 | 4957.23 | 1124.18 | 6090.98 | 6090.98 | 6090.98 |
| bytes | 2045 | 0.25 | 0.43 | 4.92 | 6840.83 | 801.52 | 7635.95 | 7635.95 | 7635.95 |
| median | 6135 | 0.00 | 0.47 | 14.62 | 5255.50 | 1070.21 | 6345.63 | 6347.13 | 21378.26 |
| lpt | 2045 | 0.35 | 0.55 | 4.84 | 5176.56 | 1087.26 | 6267.86 | 6269.36 | 21300.49 |
| protocol_beam | 2751 | 4.44 | 5.10 | 11.10 | 5058.55 | 813.12 | 5878.24 | 5879.74 | 20910.86 |
| selective | 3264 | 1.83 | 2.02 | 5.28 | 5950.65 | 1023.90 | 6972.30 | 6973.80 | 22004.93 |
| robust | 2045 | 0.37 | 0.56 | 4.97 | 5236.36 | 1084.85 | 6342.48 | 6343.98 | 21375.11 |
| anchor | 3025 | 0.89 | 1.55 | 12.73 | 5090.01 | 935.32 | 6035.17 | 6036.68 | 21067.80 |
| joint_point | 3025 | 0.94 | 1.36 | 5.63 | 5926.99 | 1064.10 | 7002.21 | 7003.71 | 22034.84 |
| joint | 3025 | 0.91 | 1.34 | 5.74 | 5974.89 | 952.10 | 6951.78 | 6953.28 | 21984.40 |
| joint_one | 3025 | 0.75 | 1.17 | 5.78 | 5968.52 | 935.61 | 6910.78 | 6912.28 | 11944.50 |

Paired warm ratios, ranges and wins for joint_one.

* cyclic / joint_one 0.877× [0.857, 0.890], 0/7 wins.
* bytes / joint_one 1.110× [1.094, 1.125], 7/7 wins.
* median / joint_one 0.918× [0.908, 0.929], 0/7 wins.
* lpt / joint_one 0.911× [0.901, 0.924], 0/7 wins.
* protocol_beam / joint_one 0.853× [0.844, 0.859], 0/7 wins.
* selective / joint_one 1.008× [1.004, 1.019], 7/7 wins.
* robust / joint_one 0.913× [0.905, 0.921], 0/7 wins.
* anchor / joint_one 0.871× [0.858, 0.894], 0/7 wins.
* joint_point / joint_one 1.012× [1.005, 1.041], 7/7 wins.
* joint / joint_one 1.012× [0.990, 1.021], 5/7 wins.

Joint_one charges 5032.22 ms of calibration from scratch.

Individual hybrid / candidate warm ratios with candidate wins.

* joint_one 0.918× [0.908, 0.929], 0/7 wins.
* joint_point 0.907× [0.882, 0.918], 0/7 wins.
* joint 0.912× [0.899, 0.936], 0/7 wins.

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 1243.44 | 1277.17 | 15983.31 |
| bytes | 5633.49 | 5598.26 | 13582.44 |
| median | 1629.10 | 1565.74 | 15964.23 |
| lpt | 3028.19 | 3437.23 | 13971.42 |
| protocol_beam | 1670.32 | 1595.53 | 14661.09 |
| selective | 3018.95 | 3246.58 | 14429.51 |
| robust | 3039.29 | 3434.10 | 14094.58 |
| anchor | 1672.69 | 1850.65 | 14596.69 |
| joint_point | 3085.27 | 3351.94 | 14430.86 |
| joint | 3141.84 | 3292.11 | 14337.62 |
| joint_one | 3163.31 | 3299.10 | 14269.49 |

Item counts in worker order and files assigned to multiple workers.

* anchor — 876, 396, 773 items. Shared files — spatial/tests/test_distance.py.
* joint_one — 646, 968, 431 items. Shared files — spatial/tests/test_distance.py.
* joint_point — 582, 1124, 339 items. Shared files — spatial/tests/test_distance.py.
* joint — 650, 424, 971 items. Shared files — spatial/tests/test_distance.py.

173 new target IDs and 47 removed source IDs.

Exploratory phase time for IDs absent from history. Worker columns are medians in ms. Share is the median fraction of all worker phase time.

| Method | Worker 0 | Worker 1 | Worker 2 | Share |
|:--|--:|--:|--:|--:|
| cyclic | 2177.9 | 492.1 | 845.6 | 27.9% |
| bytes | 706.3 | 40.3 | 2462.1 | 28.9% |
| median | 626.4 | 713.4 | 2101.5 | 27.5% |
| lpt | 0.2 | 0.0 | 3458.8 | 29.9% |
| protocol_beam | 503.8 | 2045.4 | 915.6 | 28.8% |
| selective | 154.5 | 0.8 | 3080.8 | 27.4% |
| robust | 0.2 | 0.0 | 3483.9 | 29.7% |
| anchor | 2566.9 | 0.2 | 948.0 | 29.4% |
| joint_point | 156.7 | 3074.6 | 9.2 | 27.4% |
| joint | 152.3 | 10.9 | 3007.8 | 27.1% |
| joint_one | 152.5 | 3022.0 | 10.0 | 27.1% |

Largest median new-ID phase sum under joint_one — `interpolate/tests/test_fitpack2.py::TestRectBivariateSpline::test_spline_large_2d_maxit` at 1536.5 ms.
