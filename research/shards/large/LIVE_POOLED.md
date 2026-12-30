# D106 · pandas (pooled)

All 28 parallel jobs preserved 34,671 target verdicts. The two live plans differed in 7/7 blocks.

Medians in ms. Prepare includes publication. Plan and process sum all workers. Phase and residual use the longest worker. Spread compares the longest and shortest processes. Warm excludes profile read. Scratch includes calibration and read.

| Method | Prepare | Plan | Phase | Residual | Process | Spread | Warm | Read | Prior | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 6.322 | 201.796 | 5604.830 | 4202.019 | 28058.345 | 850.971 | 9879.681 | 4.780 | 37434.589 | 47319.127 |
| scout | 0.865 | 5.478 | 4824.299 | 3081.225 | 23193.479 | 341.326 | 7974.082 | 0.000 | 0.000 | 7974.082 |
| single | 0.703 | 3.970 | 4837.833 | 3106.305 | 23514.694 | 75.439 | 7951.484 | 0.120 | 8200.131 | 16180.116 |
| robust | 0.773 | 3.970 | 4814.921 | 3055.158 | 23646.672 | 64.187 | 7975.352 | 1.114 | 8200.131 | 16278.200 |

Paired savings for robust relative to each baseline. Two jobs include the required source run and target profile read.

* warm vs median, 7/7 wins, 20.17% [18.20%, 20.57%]
* warm vs scout, 3/7 wins, -0.46% [-2.57%, 1.87%]
* warm vs single, 4/7 wins, 0.32% [-1.91%, 0.62%]
* two jobs vs scout, 3/7 wins, -0.72% [-1.84%, 1.04%]
* two jobs vs single, 4/7 wins, 0.14% [-0.94%, 0.32%]

Single striped 7/7 times and robust striped 7/7 times. Panel criterion met.
