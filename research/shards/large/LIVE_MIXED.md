# D108 · pandas (mixed)

All 28 parallel jobs preserved 51,911 target verdicts. The two live plans differed in 7/7 blocks.

Medians in ms. Prepare includes publication. Plan and process sum all workers. Phase and residual use the longest worker. Spread compares the longest and shortest processes. Warm excludes profile read. Scratch includes calibration and read.

| Method | Prepare | Plan | Phase | Residual | Process | Spread | Warm | Read | Prior | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 9.434 | 310.336 | 7899.936 | 7305.194 | 42137.312 | 1922.718 | 15363.884 | 7.307 | 44629.750 | 60003.658 |
| scout | 1.402 | 8.324 | 6608.991 | 5153.145 | 35215.795 | 129.257 | 11901.695 | 0.000 | 0.000 | 11901.695 |
| single | 1.267 | 6.551 | 6263.901 | 5235.800 | 34657.409 | 121.568 | 11690.319 | 0.289 | 11771.569 | 23450.606 |
| robust | 1.411 | 6.635 | 6259.582 | 5296.451 | 34699.153 | 99.540 | 11748.610 | 1.323 | 11771.569 | 23483.002 |

Paired savings for robust relative to each baseline. Two jobs include the required source run and target profile read.

* warm vs median, 7/7 wins, 24.10% [22.94%, 24.59%]
* warm vs scout, 6/7 wins, 1.61% [-2.11%, 2.96%]
* warm vs single, 4/7 wins, 0.04% [-0.75%, 0.68%]
* two jobs vs scout, 5/7 wins, 0.68% [-0.73%, 1.33%]
* two jobs vs single, 4/7 wins, 0.03% [-0.37%, 0.36%]

Single striped 7/7 times and robust striped 7/7 times. Panel criterion met.
