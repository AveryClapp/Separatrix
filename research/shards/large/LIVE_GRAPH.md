# D107 · networkx (graph)

All 28 parallel jobs preserved 2,244 target verdicts. The two live plans differed in 7/7 blocks.

Medians in ms. Prepare includes publication. Plan and process sum all workers. Phase and residual use the longest worker. Spread compares the longest and shortest processes. Warm excludes profile read. Scratch includes calibration and read.

| Method | Prepare | Plan | Phase | Residual | Process | Spread | Warm | Read | Prior | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.506 | 18.736 | 1866.280 | 1788.690 | 10291.490 | 613.752 | 3663.055 | 0.303 | 7689.536 | 11352.897 |
| scout | 0.750 | 2.400 | 997.597 | 1544.072 | 7656.111 | 39.292 | 2571.882 | 0.000 | 0.000 | 2571.882 |
| single | 0.638 | 1.106 | 1056.916 | 1444.729 | 7585.155 | 28.372 | 2548.939 | 0.118 | 2478.547 | 5002.073 |
| robust | 0.721 | 1.122 | 1025.335 | 1455.443 | 7697.370 | 30.296 | 2584.776 | 0.060 | 2478.547 | 5036.632 |

Paired savings for robust relative to each baseline. Two jobs include the required source run and target profile read.

* warm vs median, 7/7 wins, 31.18% [28.86%, 33.35%]
* warm vs scout, 4/7 wins, 0.63% [-1.24%, 2.06%]
* warm vs single, 1/7 wins, -1.03% [-1.41%, 0.68%]
* two jobs vs scout, 6/7 wins, 0.83% [-0.84%, 2.44%]
* two jobs vs single, 1/7 wins, -0.52% [-0.70%, 0.35%]

Single striped 0/7 times and robust striped 0/7 times. Panel criterion met.
