# D64R · NumPy core

9555 target items including 41 skips or expected failures. 9541 exact matches.

Three source jobs took 12476.85 ms. Loading and reconstruction took 7.10 ms. Serial references took 7433.73 and 7717.10 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 28665 | 0.00 | 0.01 | 3.60 | 2734.07 | 1360.87 | 4104.04 | 4104.04 | 4104.04 |
| bytes | 9555 | 0.30 | 1.06 | 6.51 | 3436.06 | 803.41 | 4249.19 | 4249.19 | 4249.19 |
| median | 28665 | 0.00 | 1.52 | 50.57 | 2158.47 | 1470.29 | 3667.94 | 3675.04 | 16151.88 |
| lpt | 9555 | 1.40 | 2.16 | 5.78 | 2314.35 | 727.12 | 3100.84 | 3107.94 | 15584.79 |
| protocol_beam | 12782 | 8.27 | 10.85 | 34.62 | 2847.69 | 934.54 | 3800.71 | 3807.81 | 16284.65 |
| selective | 9802 | 6.31 | 7.17 | 6.10 | 2217.46 | 960.40 | 3117.34 | 3124.44 | 15601.29 |
| reserve_one | 13293 | 2.07 | 4.04 | 14.70 | 1886.71 | 1286.05 | 3193.67 | 3200.77 | 7330.43 |
| lpt_one | 9555 | 1.89 | 2.65 | 6.34 | 1939.48 | 1140.60 | 3080.41 | 3087.51 | 7217.17 |
| phase | 9557 | 2.12 | 4.14 | 10.90 | 2643.02 | 935.40 | 3592.94 | 3600.04 | 7729.71 |
| nominal | 9557 | 2.12 | 4.08 | 11.03 | 2724.24 | 898.51 | 3634.80 | 3641.90 | 7771.56 |
| interval | 9557 | 2.12 | 4.06 | 10.76 | 3055.78 | 540.11 | 3616.01 | 3623.11 | 7752.77 |

Paired warm ratios, ranges and wins for interval.

* cyclic / interval 1.140× [1.120, 1.168], 7/7 wins.
* bytes / interval 1.174× [1.153, 1.233], 7/7 wins.
* median / interval 1.015× [1.003, 1.038], 7/7 wins.
* lpt / interval 0.856× [0.848, 0.870], 0/7 wins.
* protocol_beam / interval 1.054× [1.034, 1.073], 7/7 wins.
* selective / interval 0.867× [0.856, 0.883], 0/7 wins.
* reserve_one / interval 0.883× [0.871, 0.945], 0/7 wins.
* lpt_one / interval 0.852× [0.846, 0.863], 0/7 wins.
* phase / interval 0.995× [0.983, 1.026], 3/7 wins.
* nominal / interval 1.006× [0.995, 1.024], 4/7 wins.

One source job cost 4129.66 ms. The last five methods use only that job for placement and charge full history loading on first use.

Prior elapsed times summed across workers in ms. Medians over three jobs. Outside phases is protocol minus setup, call and teardown.

| Prior outcome | Items | Phases | Protocol | Outside phases |
|:--|--:|--:|--:|--:|
| Skip or expected failure | 41 | 6.67 | 279.18 | 272.46 |
| Other | 9500 | 5880.11 | 6459.50 | 579.39 |

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 1235.70 | 1149.54 | 10560.71 |
| bytes | 2145.33 | 2138.47 | 8780.04 |
| median | 23.02 | 99.04 | 10824.60 |
| lpt | 416.95 | 83.18 | 9171.66 |
| protocol_beam | 1391.81 | 1355.78 | 9270.39 |
| selective | 463.30 | 163.30 | 9115.85 |
| reserve_one | 438.26 | 44.90 | 9453.93 |
| lpt_one | 472.16 | 52.18 | 9147.16 |
| phase | 1101.37 | 940.17 | 9054.05 |
| nominal | 1284.41 | 950.85 | 9047.42 |
| interval | 1610.70 | 934.20 | 9037.70 |

Shared files and median summed claim time. Changed routes count files assigned to different worker sets than nominal.

| Method | Shared file | Claims (ms) | Changed routes |
|:--|:--|--:|--:|
| reserve_one | _core/tests/test_strings.py | 1.89 | 16 |
| lpt_one | none | 0.00 | 23 |
| phase | _core/tests/test_array_interface.py | 0.05 | 16 |
| nominal | _core/tests/test_array_interface.py | 0.05 | 0 |
| interval | _core/tests/test_array_interface.py | 0.05 | 0 |

Native fixture position on its assigned worker. Median phase time includes compilation.

| Method | First | Last | Phase time (ms) |
|:--|--:|--:|--:|
| reserve_one | 7 | 0 | 1198.75 |
| lpt_one | 7 | 0 | 1184.96 |
| phase | 0 | 7 | 976.00 |
| nominal | 0 | 7 | 968.61 |
| interval | 0 | 7 | 963.00 |
