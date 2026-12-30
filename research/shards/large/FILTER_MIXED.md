# D112 · mixed warning configuration

All 35 jobs matched 51,911 target verdicts. Medians in ms. Plan sums workers, phase and residual use the longest process. Scratch includes read and source calibration. Hits and misses sum workers per job.

| Method | Prepare | Plan | Phase | Residual | Process sum | Warm | Read | Prior | Scratch | Hits | Misses |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 9.190 | 312.965 | 7861.641 | 7302.965 | 41958.244 | 15319.530 | 8.460 | 44629.905 | 59957.894 | 0 | 0 |
| scout | 1.386 | 8.339 | 6583.848 | 5171.241 | 35285.636 | 11907.532 | 0.000 | 0.000 | 11907.532 | 0 | 0 |
| cached_scout | 1.422 | 8.309 | 6409.596 | 5092.344 | 33844.968 | 11455.096 | 0.000 | 0.000 | 11455.096 | 51914 | 3 |
| robust | 1.407 | 6.453 | 6146.021 | 5406.004 | 34232.562 | 11582.316 | 0.158 | 11771.569 | 23352.664 | 0 | 0 |
| cached_robust | 1.405 | 6.593 | 6078.773 | 5039.725 | 33469.785 | 11321.612 | 0.276 | 11771.569 | 23082.962 | 51914 | 3 |

Paired warm time saved by the first method.

* cached_scout vs scout, 7/7 wins, 3.36% [1.93%, 7.57%]
* cached_robust vs robust, 7/7 wins, 2.51% [0.95%, 5.45%]
* cached_robust vs median, 7/7 wins, 26.89% [25.80%, 27.64%]
* cached_robust vs cached_scout, 4/7 wins, 1.17% [-1.62%, 3.39%]
