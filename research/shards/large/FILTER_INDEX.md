# D110 · index warning configuration

All 35 jobs matched 12,447 target verdicts. Medians in ms. Plan sums workers, phase and residual use the longest process. Scratch includes read and source calibration. Hits and misses sum workers per job.

| Method | Prepare | Plan | Phase | Residual | Process sum | Warm | Read | Prior | Scratch | Hits | Misses |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 2.019 | 64.664 | 873.014 | 1605.833 | 7446.707 | 2509.323 | 1.539 | 6430.493 | 8941.355 | 0 | 0 |
| scout | 0.751 | 2.895 | 783.880 | 1214.817 | 6058.662 | 2058.925 | 0.000 | 0.000 | 2058.925 | 0 | 0 |
| cached_scout | 0.707 | 2.896 | 775.168 | 1198.802 | 5781.824 | 1946.974 | 0.000 | 0.000 | 1946.974 | 12450 | 3 |
| robust | 0.672 | 1.740 | 749.983 | 1266.415 | 5994.238 | 2027.478 | 0.075 | 2026.651 | 4045.012 | 0 | 0 |
| cached_robust | 0.664 | 1.765 | 764.053 | 1200.308 | 5805.732 | 1966.341 | 0.312 | 2026.651 | 3969.916 | 12450 | 3 |

Paired warm time saved by the first method.

* cached_scout vs scout, 7/7 wins, 4.51% [3.37%, 5.65%]
* cached_robust vs robust, 7/7 wins, 3.02% [2.35%, 4.92%]
* cached_robust vs median, 7/7 wins, 21.84% [21.63%, 22.72%]
* cached_robust vs cached_scout, 2/7 wins, -0.17% [-1.54%, 0.15%]
