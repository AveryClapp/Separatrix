# D179 · scikit-learn 1.9.0

All 56 jobs matched 3,851 verdicts, 300 IDs new. Calibration with extraction and writing took 8716.41 ms for one job and 26514.33 ms for three.

Signal files covering 589 cases in manifest order.

* feature_selection/tests/test_mutual_info.py (4 mentions)
* feature_selection/tests/test_rfe.py (4 mentions)
* compose/tests/test_column_transformer.py (9 mentions)
* metrics/tests/test_classification.py (2 mentions)

Positions differing from queue before live claims, including private files.

* ungrouped differs at 10 positions. Worker zero starts with 1 file versus 4.
* cold differs at 17 positions. Worker zero starts with 4 files versus 4.
* one differs at 5 positions. Worker zero starts with 4 files versus 4.

Medians in ms. Prepare includes routing and signal extraction
when applicable. Plan, phase and process sum all workers. Signal
and new are overlapping subsets of phase time. Gap is longest
minus shortest worker duration. Warm includes the read.

| Arm | Read | Prepare | Plan | Phase | Signal | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.58 | 0.79 | 25.95 | 20428.48 | 7590.49 | 2604.58 | 26741.68 | 769.39 | 9196.40 | 35710.73 |
| bytes | 0.00 | 0.64 | 7.05 | 17529.61 | 5813.57 | 348.17 | 22452.59 | 4549.05 | 9004.19 | 9004.19 |
| pool | 0.60 | 1.05 | 7.34 | 18990.32 | 5931.81 | 1223.34 | 23926.54 | 1097.04 | 8566.16 | 35080.49 |
| signal | 0.59 | 2.18 | 7.59 | 19233.00 | 5979.30 | 1313.02 | 23995.34 | 1001.69 | 8623.58 | 35137.91 |
| ungrouped | 0.59 | 2.07 | 0.76 | 18651.94 | 6098.05 | 1412.05 | 23625.14 | 279.93 | 8090.25 | 34604.58 |
| cold | 0.00 | 1.46 | 0.67 | 18485.52 | 6149.04 | 1388.49 | 23316.57 | 1113.54 | 8291.07 | 8291.07 |
| one | 3.02 | 1.87 | 0.62 | 19134.73 | 6181.53 | 1402.57 | 24213.54 | 24.70 | 8095.16 | 16811.57 |
| queue | 0.62 | 2.08 | 0.66 | 19375.59 | 6134.35 | 1404.17 | 24349.49 | 40.08 | 8142.44 | 34656.76 |

Paired median savings and wins out of seven.

| Candidate | Control | Warm | Warm range | Scratch |
|:--|:--|--:|--:|--:|
| queue | median | 11.36% (7) | 7.03% to 13.63% | 2.93% (7) |
| queue | bytes | 11.46% (7) | 6.54% to 23.37% | -283.39% (0) |
| queue | pool | 5.01% (5) | -2.86% to 13.32% | 1.20% (5) |
| queue | signal | 7.45% (7) | 2.26% to 7.63% | 1.83% (7) |
| queue | ungrouped | 0.50% (4) | -7.86% to 4.46% | 0.12% (4) |
| queue | cold | 1.10% (4) | -3.49% to 8.81% | -316.02% (0) |
| queue | one | -0.58% (3) | -8.15% to 5.34% | -106.15% (0) |
| cold | bytes | 7.80% (7) | 4.26% to 25.96% | 7.80% (7) |

Queue criterion missed. Cold criterion met.
