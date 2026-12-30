# D104 · pandas (index)

All 28 parallel jobs preserved 12,447 target verdicts. The two live plans differed in 7/7 blocks.

Medians in ms. Prepare includes publication. Plan and process sum all workers. Phase and residual use the longest worker. Spread compares the longest and shortest processes. Warm excludes profile read. Scratch includes calibration and read.

| Method | Prepare | Plan | Phase | Residual | Process | Spread | Warm | Read | Prior | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 2.005 | 64.874 | 869.590 | 1594.777 | 7412.119 | 27.449 | 2502.948 | 1.547 | 6430.493 | 8935.041 |
| scout | 0.678 | 2.954 | 772.518 | 1254.779 | 6007.907 | 35.716 | 2022.992 | 0.000 | 0.000 | 2022.992 |
| single | 0.626 | 1.718 | 796.080 | 1203.291 | 6050.018 | 21.917 | 2033.945 | 0.328 | 2026.651 | 4037.522 |
| robust | 0.682 | 1.808 | 756.636 | 1279.325 | 6118.798 | 29.389 | 2069.653 | 0.066 | 2026.651 | 4099.495 |

Paired savings for robust relative to each baseline. Two jobs include the required source run and target profile read.

* warm vs median, 7/7 wins, 18.05% [13.66%, 19.74%]
* warm vs scout, 3/7 wins, -1.15% [-4.61%, 0.70%]
* warm vs single, 2/7 wins, -0.98% [-6.97%, 1.34%]
* two jobs vs scout, 0/7 wins, -0.65% [-2.60%, -0.46%]
* two jobs vs single, 2/7 wins, -0.49% [-3.46%, 0.67%]

Single striped 0/7 times and robust striped 0/7 times. Panel criterion met.
