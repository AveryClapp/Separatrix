# D65 · indivisible NumPy fixture replay

9555 target items including 41 skips or expected failures. 9541 exact matches.

Three source jobs took 12221.23 ms. Loading and reconstruction took 7.58 ms. Serial references took 7173.06 and 7252.81 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 28665 | 0.00 | 0.01 | 3.85 | 2763.80 | 1365.33 | 4138.85 | 4138.85 | 4138.85 |
| bytes | 9555 | 0.30 | 1.05 | 6.87 | 3410.47 | 801.97 | 4213.73 | 4213.73 | 4213.73 |
| median | 28665 | 0.00 | 1.53 | 50.24 | 2152.63 | 1510.03 | 3678.42 | 3686.00 | 15907.23 |
| lpt | 9555 | 1.44 | 2.19 | 6.05 | 2410.87 | 708.96 | 3137.52 | 3145.10 | 15366.33 |
| protocol_beam | 10544 | 8.38 | 10.95 | 29.64 | 2716.23 | 845.17 | 3586.26 | 3593.84 | 15815.07 |
| selective | 9609 | 6.01 | 6.83 | 6.05 | 2375.07 | 723.32 | 3151.32 | 3158.90 | 15380.13 |
| reserve_one | 13293 | 2.07 | 4.02 | 13.04 | 1894.10 | 1282.83 | 3197.71 | 3205.30 | 7266.65 |
| lpt_one | 9555 | 1.89 | 2.68 | 6.66 | 2373.69 | 718.03 | 3113.88 | 3121.46 | 7182.81 |
| phase | 9557 | 2.14 | 4.08 | 10.85 | 2686.77 | 927.36 | 3616.69 | 3624.28 | 7685.63 |
| nominal | 9557 | 2.12 | 4.35 | 10.48 | 3117.51 | 541.09 | 3672.36 | 3679.95 | 7741.30 |
| interval | 9557 | 2.22 | 4.23 | 10.88 | 3077.48 | 542.52 | 3649.59 | 3657.18 | 7718.53 |
| indivisible | 9707 | 3.35 | 5.30 | 10.35 | 2130.22 | 976.52 | 3154.39 | 3161.98 | 7223.33 |

Paired warm ratios, ranges and wins for indivisible.

* cyclic / indivisible 1.340× [1.264, 1.617], 7/7 wins.
* bytes / indivisible 1.367× [1.284, 1.386], 7/7 wins.
* median / indivisible 1.176× [1.138, 1.197], 7/7 wins.
* lpt / indivisible 0.996× [0.963, 1.022], 3/7 wins.
* protocol_beam / indivisible 1.139× [1.097, 1.187], 7/7 wins.
* selective / indivisible 0.999× [0.987, 1.045], 3/7 wins.
* reserve_one / indivisible 1.019× [0.985, 1.352], 6/7 wins.
* lpt_one / indivisible 0.993× [0.953, 1.089], 2/7 wins.
* phase / indivisible 1.156× [1.140, 1.191], 7/7 wins.
* nominal / indivisible 1.180× [1.155, 1.214], 7/7 wins.
* interval / indivisible 1.161× [1.114, 1.189], 7/7 wins.

One source job cost 4061.35 ms. The last six methods use only that job for placement and charge full history loading on first use.

Prior elapsed times summed across workers in ms. Medians over three jobs. Outside phases is protocol minus setup, call and teardown.

| Prior outcome | Items | Phases | Protocol | Outside phases |
|:--|--:|--:|--:|--:|
| Skip or expected failure | 41 | 6.43 | 264.38 | 257.95 |
| Other | 9500 | 5801.95 | 6359.42 | 557.46 |

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 1245.60 | 1161.16 | 10578.08 |
| bytes | 2119.34 | 2117.80 | 8759.56 |
| median | 87.72 | 145.94 | 10840.38 |
| lpt | 457.40 | 74.70 | 9205.36 |
| protocol_beam | 1454.93 | 1095.09 | 9109.93 |
| selective | 465.11 | 76.09 | 9269.64 |
| reserve_one | 423.69 | 49.84 | 9440.55 |
| lpt_one | 436.35 | 81.61 | 9198.63 |
| phase | 1125.46 | 962.13 | 9087.58 |
| nominal | 1650.70 | 941.47 | 9100.59 |
| interval | 1619.28 | 936.35 | 9101.95 |
| indivisible | 338.08 | 39.21 | 9367.43 |

Shared files and median summed claim time. Changed routes count files assigned to different worker sets than nominal.

| Method | Shared file | Claims (ms) | Changed routes |
|:--|:--|--:|--:|
| reserve_one | _core/tests/test_strings.py | 1.91 | 19 |
| lpt_one | none | 0.00 | 17 |
| phase | _core/tests/test_array_interface.py | 0.05 | 11 |
| nominal | _core/tests/test_array_interface.py | 0.05 | 0 |
| interval | _core/tests/test_array_interface.py | 0.05 | 0 |
| indivisible | _core/tests/test_einsum.py | 0.20 | 17 |

Native fixture position on its assigned worker. Median phase time includes compilation.

| Method | First | Last | Phase time (ms) |
|:--|--:|--:|--:|
| reserve_one | 0 | 0 | 1196.82 |
| lpt_one | 7 | 0 | 1193.38 |
| phase | 0 | 7 | 1002.54 |
| nominal | 0 | 7 | 994.85 |
| interval | 0 | 7 | 985.44 |
| indivisible | 7 | 0 | 1169.21 |
