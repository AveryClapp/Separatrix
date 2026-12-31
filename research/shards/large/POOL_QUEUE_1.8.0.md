# D180 · scikit-learn 1.8.0

All 56 jobs matched 3,863 verdicts, 710 IDs new. Calibration with extraction and writing took 8907.91 ms for one job and 26660.28 ms for three.

Signal files covering 831 cases in manifest order.

* feature_selection/tests/test_mutual_info.py (4 mentions)
* feature_selection/tests/test_rfe.py (4 mentions)
* compose/tests/test_column_transformer.py (9 mentions)
* metrics/tests/test_classification.py (2 mentions)

Positions differing from queue before live claims, including private files.

* ungrouped differs at 8 positions. Worker zero starts with 1 file versus 4.
* cold differs at 19 positions. Worker zero starts with 4 files versus 4.
* one differs at 0 positions. Worker zero starts with 4 files versus 4.

Medians in ms. Prepare includes routing and signal extraction
when applicable. Plan, phase and process sum all workers. Signal
and new are overlapping subsets of phase time. Gap is longest
minus shortest worker duration. Warm includes the read.

| Arm | Read | Prepare | Plan | Phase | Signal | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.49 | 0.65 | 24.74 | 20687.06 | 7768.76 | 1166.01 | 26756.16 | 1295.06 | 9582.14 | 36242.41 |
| bytes | 0.00 | 0.64 | 7.23 | 19036.23 | 5524.77 | 1146.08 | 23800.58 | 2133.92 | 9174.03 | 9174.03 |
| pool | 0.53 | 1.13 | 7.99 | 17163.74 | 5607.31 | 1127.84 | 21883.07 | 1057.98 | 7929.45 | 34589.73 |
| signal | 0.49 | 2.00 | 7.28 | 17907.17 | 5485.25 | 1172.49 | 22527.07 | 1008.72 | 8143.13 | 34803.41 |
| ungrouped | 0.50 | 1.92 | 0.67 | 18217.48 | 4734.09 | 1081.33 | 23110.27 | 28.94 | 7717.89 | 34378.17 |
| cold | 0.00 | 1.40 | 0.67 | 16904.96 | 5574.26 | 1140.51 | 21734.15 | 933.30 | 7607.67 | 7607.67 |
| one | 0.66 | 1.74 | 0.65 | 17634.07 | 5502.53 | 1073.90 | 22543.71 | 34.16 | 7541.47 | 16449.38 |
| queue | 0.49 | 1.89 | 0.65 | 18741.81 | 5478.64 | 1094.81 | 23670.96 | 38.93 | 7917.32 | 34577.60 |

Paired median savings and wins out of seven.

| Candidate | Control | Warm | Warm range | Scratch |
|:--|:--|--:|--:|--:|
| queue | median | 18.85% (7) | 14.53% to 22.11% | 5.00% (7) |
| queue | bytes | 11.62% (7) | 8.08% to 20.45% | -279.42% (0) |
| queue | pool | 1.00% (4) | -7.33% to 9.15% | 0.24% (4) |
| queue | signal | 4.28% (4) | -5.73% to 14.89% | 1.03% (4) |
| queue | ungrouped | 2.21% (4) | -6.86% to 8.39% | 0.53% (4) |
| queue | cold | -3.82% (2) | -8.28% to 3.98% | -353.43% (0) |
| queue | one | -0.77% (3) | -8.71% to 5.19% | -108.66% (0) |
| cold | bytes | 17.07% (7) | 7.36% to 19.24% | 17.07% (7) |

Queue criterion missed. Cold criterion met.
