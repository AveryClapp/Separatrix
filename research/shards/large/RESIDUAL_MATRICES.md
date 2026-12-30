# D67 · SciPy sparse and dense matrices

3121 target items including 282 skips or expected failures. 2809 exact matches.

Three source jobs took 7630.97 ms. Loading and reconstruction took 2.42 ms. Serial references took 3590.90 and 3762.88 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 9363 | 0.00 | 0.01 | 10.51 | 928.20 | 1446.36 | 2393.53 | 2393.53 | 2393.53 |
| bytes | 3121 | 0.29 | 0.56 | 11.77 | 771.93 | 1244.29 | 2023.73 | 2023.73 | 2023.73 |
| median | 9363 | 0.00 | 0.59 | 27.47 | 843.99 | 1479.38 | 2341.92 | 2344.34 | 9975.31 |
| lpt | 3121 | 0.51 | 0.78 | 12.86 | 621.24 | 1367.39 | 1997.86 | 2000.28 | 9631.25 |
| protocol_beam | 4436 | 7.00 | 7.98 | 22.56 | 779.39 | 1252.49 | 2048.66 | 2051.08 | 9682.05 |
| selective | 3184 | 2.39 | 2.66 | 12.61 | 632.23 | 1389.62 | 2044.04 | 2046.46 | 9677.44 |
| reserve_one | 4071 | 0.73 | 1.49 | 14.04 | 585.64 | 1187.51 | 1832.54 | 1834.96 | 4389.18 |
| lpt_one | 3121 | 0.68 | 0.96 | 13.41 | 680.65 | 1277.01 | 1961.18 | 1963.60 | 4517.82 |
| phase | 3127 | 0.85 | 1.71 | 13.30 | 719.42 | 1229.03 | 1965.58 | 1968.00 | 4522.22 |
| nominal | 3127 | 0.82 | 1.58 | 13.05 | 685.18 | 1246.90 | 1944.19 | 1946.61 | 4500.84 |
| interval | 3159 | 0.91 | 1.69 | 13.02 | 654.00 | 1314.56 | 1969.74 | 1972.16 | 4526.38 |
| indivisible | 3159 | 1.35 | 2.11 | 13.02 | 676.67 | 1287.96 | 1974.81 | 1977.24 | 4531.46 |
| crossing | 3159 | 2.14 | 2.91 | 13.19 | 647.97 | 1272.33 | 1968.41 | 1970.83 | 4525.05 |
| local | 3121 | 8.60 | 8.90 | 12.45 | 653.93 | 1251.26 | 1921.25 | 1923.67 | 4477.89 |
| refine | 3159 | 9.82 | 10.74 | 12.93 | 653.21 | 1297.45 | 1979.40 | 1981.82 | 4536.04 |

Paired warm ratios, ranges and wins for refine.

* cyclic / refine 1.185× [1.115, 1.554], 7/7 wins.
* bytes / refine 0.986× [0.948, 1.162], 3/7 wins.
* median / refine 1.203× [1.059, 1.551], 7/7 wins.
* lpt / refine 1.002× [0.912, 1.058], 4/7 wins.
* protocol_beam / refine 1.053× [0.929, 1.083], 6/7 wins.
* selective / refine 1.036× [0.962, 1.103], 5/7 wins.
* reserve_one / refine 0.926× [0.838, 0.983], 0/7 wins.
* lpt_one / refine 1.016× [0.927, 1.263], 4/7 wins.
* phase / refine 0.981× [0.931, 1.074], 3/7 wins.
* nominal / refine 0.964× [0.933, 1.078], 2/7 wins.
* interval / refine 0.985× [0.933, 1.272], 3/7 wins.
* indivisible / refine 0.977× [0.893, 1.168], 3/7 wins.
* crossing / refine 0.984× [0.842, 1.064], 2/7 wins.
* local / refine 0.973× [0.922, 1.046], 2/7 wins.

One source job cost 2554.22 ms. The last nine methods use only that job for placement and charge full history loading on first use.

Prior elapsed times summed across workers in ms. Medians over three jobs. Outside phases is protocol minus setup, call and teardown.

| Prior outcome | Items | Phases | Protocol | Outside phases |
|:--|--:|--:|--:|--:|
| Skip or expected failure | 272 | 40.83 | 146.67 | 105.84 |
| Other | 2611 | 1731.69 | 1925.02 | 192.50 |

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 191.79 | 137.05 | 6942.40 |
| bytes | 853.00 | 1011.20 | 4954.57 |
| median | 109.41 | 64.76 | 6927.95 |
| lpt | 361.86 | 551.30 | 5013.33 |
| protocol_beam | 176.07 | 446.55 | 5719.98 |
| selective | 372.60 | 605.25 | 5062.88 |
| reserve_one | 304.15 | 36.28 | 5364.36 |
| lpt_one | 392.07 | 502.77 | 5049.62 |
| phase | 272.10 | 330.53 | 5283.18 |
| nominal | 350.66 | 479.43 | 4999.47 |
| interval | 290.11 | 371.46 | 5224.01 |
| indivisible | 328.20 | 365.46 | 5192.50 |
| crossing | 283.85 | 376.44 | 5112.54 |
| local | 318.12 | 551.17 | 4899.30 |
| refine | 275.57 | 368.52 | 5183.64 |

Shared files and median summed claim time. Changed routes count files assigned to different worker sets than nominal.

| Method | Shared file | Claims (ms) | Changed routes |
|:--|:--|--:|--:|
| reserve_one | linalg/tests/test_batch.py | 1.12 | 20 |
| lpt_one | none | 0.00 | 3 |
| phase | sparse/tests/test_spfuncs.py | 0.05 | 17 |
| nominal | sparse/tests/test_spfuncs.py | 0.04 | 0 |
| interval | sparse/tests/test_csc.py | 0.20 | 16 |
| indivisible | sparse/tests/test_csc.py | 0.24 | 16 |
| crossing | sparse/tests/test_csc.py | 0.20 | 16 |
| local | none | 0.00 | 8 |
| refine | sparse/tests/test_csc.py | 0.20 | 16 |

File assignment differences and paired wall ratios. Wins refer to the second method.

* indivisible / crossing — 0 changed files, 1.013×, 4/7 wins.
* lpt_one / local — 8 changed files, 1.045×, 5/7 wins.
* crossing / refine — 0 changed files, 0.984×, 2/7 wins.
* local / refine — 15 changed files, 0.973×, 2/7 wins.
