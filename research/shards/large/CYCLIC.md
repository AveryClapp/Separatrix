# D26 · SciPy ndimage release transfer

5106 target items including 12 skips or expected failures. Timing matches by exact ID, prefix removal and extended lookup were 185, 185 and 4903 respectively.

Source calibration 6487.5 ms. Serial target reference 2698.6 ms.

Medians in milliseconds. Planning sums overlapping worker calls. Items and residual refer to the longest worker. Payback is estimated jobs versus cyclic.

| Policy | Input preparation | Planning | Items | Residual | Warm | Cold | Payback |
|:--|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.010 | 3.310 | 747.171 | 815.820 | 1565.774 | 1565.774 | — |
| matched | 1.217 | 26.789 | 724.820 | 825.044 | 1557.599 | 8045.137 | 1068 |
| extended | 1.211 | 32.771 | 716.995 | 814.161 | 1551.390 | 8038.928 | 381 |
| energy | 1.181 | 38.454 | 710.197 | 814.071 | 1555.923 | 8043.461 | 331 |

Paired warm wall ratios with observed ranges and wins for the denominator.

* extended / energy 0.998× [0.905, 1.027], 3/7 wins.
* matched / extended 1.007× [0.989, 1.063], 5/7 wins.
* cyclic / matched 1.004× [0.973, 1.023], 5/7 wins.
* cyclic / extended 1.011× [0.993, 1.034], 5/7 wins.
* cyclic / energy 1.013× [0.899, 1.037], 6/7 wins.
