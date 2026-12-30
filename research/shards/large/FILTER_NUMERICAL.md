# D111 · numerical warning configuration

All 35 jobs matched 1,531 target verdicts. Medians in ms. Plan sums workers, phase and residual use the longest process. Scratch includes read and source calibration. Hits and misses sum workers per job.

| Method | Prepare | Plan | Phase | Residual | Process sum | Warm | Read | Prior | Scratch | Hits | Misses |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.371 | 11.871 | 1440.700 | 1365.238 | 8147.869 | 2815.137 | 0.197 | 8975.880 | 11791.214 | 0 | 0 |
| scout | 0.423 | 1.533 | 1753.509 | 916.033 | 7374.286 | 2672.807 | 0.000 | 0.000 | 2672.807 | 0 | 0 |
| cached_scout | 0.411 | 1.578 | 1707.675 | 912.999 | 7312.345 | 2640.354 | 0.000 | 0.000 | 2640.354 | 1531 | 6 |
| robust | 0.325 | 0.330 | 1227.277 | 1192.802 | 7153.929 | 2391.207 | 0.095 | 2529.152 | 4889.833 | 0 | 0 |
| cached_robust | 0.320 | 0.319 | 1203.031 | 1194.174 | 7172.348 | 2396.814 | 0.039 | 2529.152 | 4941.967 | 1531 | 6 |

Paired warm time saved by the first method.

* cached_scout vs scout, 6/7 wins, 1.25% [-0.27%, 4.50%]
* cached_robust vs robust, 3/7 wins, -2.33% [-6.01%, 5.91%]
* cached_robust vs median, 7/7 wins, 14.29% [9.55%, 21.47%]
* cached_robust vs cached_scout, 7/7 wins, 8.59% [6.10%, 14.09%]
