# D105 · scipy (numerical)

All 28 parallel jobs preserved 1,531 target verdicts. The two live plans differed in 4/7 blocks.

Medians in ms. Prepare includes publication. Plan and process sum all workers. Phase and residual use the longest worker. Spread compares the longest and shortest processes. Warm excludes profile read. Scratch includes calibration and read.

| Method | Prepare | Plan | Phase | Residual | Process | Spread | Warm | Read | Prior | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.358 | 11.982 | 1375.839 | 1370.983 | 7898.947 | 164.390 | 2737.402 | 0.203 | 8975.880 | 11713.477 |
| scout | 0.448 | 1.548 | 1741.491 | 914.058 | 7260.316 | 314.329 | 2627.403 | 0.000 | 0.000 | 2627.403 |
| single | 0.302 | 0.312 | 1313.437 | 1053.650 | 7070.023 | 11.555 | 2369.415 | 0.050 | 2529.152 | 4944.218 |
| robust | 0.318 | 0.314 | 1328.977 | 1162.941 | 7219.516 | 12.563 | 2416.201 | 0.084 | 2529.152 | 4871.046 |

Paired savings for robust relative to each baseline. Two jobs include the required source run and target profile read.

* warm vs median, 7/7 wins, 14.78% [8.09%, 17.50%]
* warm vs scout, 7/7 wins, 8.91% [3.52%, 14.19%]
* warm vs single, 2/7 wins, -1.32% [-12.22%, 9.22%]
* two jobs vs scout, 7/7 wins, 6.77% [2.84%, 8.39%]
* two jobs vs single, 2/7 wins, -0.65% [-5.67%, 4.63%]

Single striped 0/7 times and robust striped 0/7 times. Panel criterion met.
