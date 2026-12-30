# D62 · pandas frames and series

14803 target items including 653 skips or expected failures. 14789 exact matches.

Three source jobs took 12268.85 ms. Loading and reconstruction took 12.37 ms. Serial references took 9683.93 and 9392.89 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 44409 | 0.00 | 0.01 | 4.44 | 2755.65 | 2280.47 | 5047.37 | 5047.37 | 5047.37 |
| bytes | 14803 | 0.43 | 1.65 | 7.81 | 2082.49 | 2041.50 | 4158.12 | 4158.12 | 4158.12 |
| median | 44409 | 0.00 | 2.88 | 83.28 | 2763.69 | 2094.69 | 4908.66 | 4921.02 | 17189.88 |
| lpt | 14803 | 2.48 | 3.73 | 7.54 | 1888.49 | 2118.54 | 4037.07 | 4049.44 | 16318.29 |
| protocol_beam | 16858 | 16.25 | 20.69 | 54.23 | 2238.87 | 1906.56 | 4184.03 | 4196.39 | 16465.25 |
| selective | 14828 | 11.00 | 12.23 | 7.25 | 2004.56 | 2131.36 | 4149.06 | 4161.42 | 16430.28 |
| reserve_one | 16829 | 3.56 | 7.23 | 17.09 | 2358.17 | 1708.78 | 4108.72 | 4121.08 | 8163.64 |
| slack | 17893 | 6.39 | 7.68 | 6.59 | 3171.54 | 1742.32 | 4944.33 | 4944.33 | 4944.33 |
| budget | 21023 | 81.23 | 82.65 | 8.97 | 3344.37 | 1582.88 | 5076.58 | 5076.58 | 5076.58 |
| count | 14803 | 0.53 | 1.84 | 7.82 | 3265.15 | 1392.18 | 4678.73 | 4678.73 | 5689.24 |
| mixed | 14803 | 0.53 | 1.80 | 7.22 | 2909.46 | 1858.60 | 4825.80 | 4825.80 | 5836.31 |
| largest | 24359 | 0.53 | 1.81 | 8.63 | 3330.14 | 1141.26 | 4529.61 | 4529.61 | 5540.13 |
| hedge | 24359 | 1.40 | 2.71 | 8.92 | 3309.70 | 1162.89 | 4491.22 | 4491.22 | 5501.73 |

Paired warm ratios, ranges and wins for hedge.

* cyclic / hedge 1.145× [1.081, 1.384], 7/7 wins.
* bytes / hedge 0.927× [0.916, 1.020], 2/7 wins.
* median / hedge 1.103× [1.029, 1.165], 7/7 wins.
* lpt / hedge 0.899× [0.867, 1.151], 1/7 wins.
* protocol_beam / hedge 0.930× [0.906, 1.125], 2/7 wins.
* selective / hedge 0.924× [0.850, 1.063], 2/7 wins.
* reserve_one / hedge 0.914× [0.880, 0.942], 0/7 wins.
* slack / hedge 1.088× [1.043, 1.255], 7/7 wins.
* budget / hedge 1.129× [1.073, 1.278], 7/7 wins.
* count / hedge 1.077× [1.030, 1.370], 7/7 wins.
* mixed / hedge 1.076× [1.022, 1.103], 7/7 wins.
* largest / hedge 1.012× [0.960, 1.128], 5/7 wins.

Collection took 1008.99 ms, 1010.51 ms with counting and publication. Count, mixed, largest and hedge pay this from scratch and read the manifest on every job. 3 of 53 file counts changed.

Prior elapsed times summed across workers in ms. Medians over three jobs. Outside phases is protocol minus setup, call and teardown.

| Prior outcome | Items | Phases | Protocol | Outside phases |
|:--|--:|--:|--:|--:|
| Skip or expected failure | 653 | 130.73 | 1547.28 | 1416.55 |
| Other | 14138 | 6397.17 | 7930.64 | 1533.47 |

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 790.00 | 616.66 | 13973.52 |
| bytes | 1081.88 | 618.48 | 11795.98 |
| median | 750.12 | 101.07 | 14570.78 |
| lpt | 800.25 | 188.83 | 11816.02 |
| protocol_beam | 877.29 | 140.04 | 12281.28 |
| selective | 725.26 | 211.92 | 12057.92 |
| reserve_one | 476.92 | 46.03 | 12144.20 |
| slack | 1795.23 | 1878.27 | 11795.51 |
| budget | 1833.20 | 1172.24 | 12458.33 |
| count | 2104.14 | 1927.61 | 11100.87 |
| mixed | 1168.25 | 1458.66 | 11501.66 |
| largest | 1961.65 | 647.69 | 12315.88 |
| hedge | 1951.83 | 631.22 | 12237.21 |

Shared items and summed median worker claim time per job.

| Method | Shared files | Prior | Target | Claims (ms) |
|:--|:--|--:|--:|--:|
| reserve_one | tests/frame/test_stack_unstack.py | 1013 | 1013 | 2.07 |
| slack | tests/frame/test_constructors.py, tests/series/test_constructors.py | 1545 | 1545 | 2.25 |
| budget | tests/frame/test_constructors.py, tests/frame/test_reductions.py, tests/series/test_constructors.py | 3110 | 3110 | 6.30 |
| largest | tests/series/test_arithmetic.py | 4778 | 4778 | 6.69 |
| hedge | tests/series/test_arithmetic.py | 4778 | 4778 | 5.27 |
