# D66R · SciPy signal processing

1162 target items including 0 skips or expected failures. 1059 exact matches.

Three source jobs took 4552.72 ms. Loading and reconstruction took 0.95 ms. Serial references took 2213.55 and 2163.63 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 3486 | 0.00 | 0.01 | 3.67 | 498.03 | 1274.79 | 1765.52 | 1765.52 | 1765.52 |
| bytes | 1162 | 0.23 | 0.34 | 5.43 | 667.79 | 1259.72 | 1926.85 | 1926.85 | 1926.85 |
| median | 3486 | 0.00 | 0.37 | 10.71 | 429.03 | 1301.81 | 1730.91 | 1731.86 | 6284.58 |
| lpt | 1162 | 0.22 | 0.33 | 5.24 | 419.14 | 1183.33 | 1600.40 | 1601.36 | 6154.08 |
| protocol_beam | 1207 | 3.66 | 4.12 | 9.25 | 413.08 | 1193.99 | 1609.66 | 1610.61 | 6163.33 |
| selective | 1164 | 1.03 | 1.14 | 5.49 | 436.58 | 1161.94 | 1614.97 | 1615.93 | 6168.65 |
| reserve_one | 1642 | 0.31 | 0.78 | 5.01 | 403.91 | 1234.23 | 1615.02 | 1615.97 | 3127.90 |
| lpt_one | 1162 | 0.27 | 0.38 | 5.45 | 412.74 | 1194.16 | 1613.03 | 1613.98 | 3125.91 |
| phase | 1166 | 0.35 | 0.81 | 4.80 | 417.43 | 1209.18 | 1628.86 | 1629.81 | 3141.74 |
| nominal | 1166 | 0.35 | 0.83 | 4.80 | 444.69 | 1178.68 | 1628.63 | 1629.58 | 3141.51 |
| interval | 1190 | 0.38 | 0.84 | 4.77 | 404.91 | 1196.11 | 1596.75 | 1597.71 | 3109.64 |
| indivisible | 1190 | 0.53 | 0.98 | 4.93 | 415.61 | 1182.74 | 1593.36 | 1594.31 | 3106.24 |
| crossing | 1210 | 0.85 | 1.30 | 4.92 | 401.71 | 1222.87 | 1626.92 | 1627.88 | 3139.80 |
| local | 1162 | 0.90 | 1.00 | 5.31 | 414.21 | 1178.65 | 1594.99 | 1595.94 | 3107.87 |
| refine | 1210 | 1.32 | 1.75 | 4.97 | 406.35 | 1187.96 | 1610.36 | 1611.31 | 3123.24 |

Paired warm ratios, ranges and wins for refine.

* cyclic / refine 1.105× [1.001, 1.141], 7/7 wins.
* bytes / refine 1.166× [1.165, 1.289], 7/7 wins.
* median / refine 1.094× [1.025, 1.163], 7/7 wins.
* lpt / refine 0.991× [0.917, 1.075], 2/7 wins.
* protocol_beam / refine 1.014× [0.997, 1.319], 6/7 wins.
* selective / refine 1.017× [0.985, 1.130], 4/7 wins.
* reserve_one / refine 1.034× [0.909, 1.110], 5/7 wins.
* lpt_one / refine 0.995× [0.921, 1.333], 3/7 wins.
* phase / refine 1.003× [0.951, 1.032], 4/7 wins.
* nominal / refine 1.005× [0.993, 1.115], 6/7 wins.
* interval / refine 1.000× [0.949, 1.029], 3/7 wins.
* indivisible / refine 0.993× [0.942, 1.059], 3/7 wins.
* crossing / refine 1.003× [0.916, 1.259], 4/7 wins.
* local / refine 1.003× [0.922, 1.007], 4/7 wins.

One source job cost 1511.93 ms. The last nine methods use only that job for placement and charge full history loading on first use.

Prior elapsed times summed across workers in ms. Medians over three jobs. Outside phases is protocol minus setup, call and teardown.

| Prior outcome | Items | Phases | Protocol | Outside phases |
|:--|--:|--:|--:|--:|
| Skip or expected failure | 0 | 0.00 | 0.00 | 0.00 |
| Other | 1124 | 1037.38 | 1114.92 | 77.43 |

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 128.90 | 108.51 | 5080.85 |
| bytes | 447.43 | 500.51 | 4817.43 |
| median | 29.47 | 30.14 | 5167.83 |
| lpt | 12.63 | 24.31 | 4775.41 |
| protocol_beam | 26.46 | 32.92 | 4765.11 |
| selective | 26.69 | 24.96 | 4776.66 |
| reserve_one | 65.20 | 4.13 | 4832.48 |
| lpt_one | 12.39 | 19.77 | 4791.83 |
| phase | 19.43 | 10.06 | 4865.69 |
| nominal | 22.03 | 23.99 | 4831.08 |
| interval | 13.89 | 5.92 | 4759.63 |
| indivisible | 12.17 | 7.59 | 4765.68 |
| crossing | 35.77 | 8.46 | 4854.51 |
| local | 11.70 | 17.75 | 4744.18 |
| refine | 39.12 | 7.10 | 4806.15 |

Shared files and median summed claim time. Changed routes count files assigned to different worker sets than nominal.

| Method | Shared file | Claims (ms) | Changed routes |
|:--|:--|--:|--:|
| reserve_one | signal/tests/test_short_time_fft.py | 0.37 | 13 |
| lpt_one | none | 0.00 | 2 |
| phase | signal/tests/test_max_len_seq.py | 0.04 | 4 |
| nominal | signal/tests/test_max_len_seq.py | 0.05 | 0 |
| interval | signal/tests/test_savitzky_golay.py | 0.15 | 4 |
| indivisible | signal/tests/test_savitzky_golay.py | 0.14 | 4 |
| crossing | signal/tests/test_cont2discrete.py | 0.19 | 6 |
| local | none | 0.00 | 2 |
| refine | signal/tests/test_cont2discrete.py | 0.21 | 6 |

File assignment differences and paired wall ratios. Wins refer to the second method.

* indivisible / crossing — 5 changed files, 0.985×, 3/7 wins.
* lpt_one / local — 0 changed files, 0.999×, 3/7 wins.
* crossing / refine — 0 changed files, 1.003×, 4/7 wins.
* local / refine — 7 changed files, 1.003×, 4/7 wins.
