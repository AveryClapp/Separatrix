# D181 · new scikit-learn files

All 35 targets matched 218 verdicts, 8 IDs new. Hybrid calibration on 211 source cases including serialization cost 10837.42 ms. Signal refers to the syntax group.

| File | Text | Syntax |
|:--|--:|--:|
| neighbors/tests/test_kd_tree.py | 1 | 1 |
| manifold/tests/test_mds.py | 1 | 1 |
| cluster/tests/test_mean_shift.py | 1 | 1 |
| covariance/tests/test_graphical_lasso.py | 2 | 0 |
| neighbors/tests/test_ball_tree.py | 0 | 0 |
| cluster/tests/test_affinity_propagation.py | 0 | 0 |
| cluster/tests/test_dbscan.py | 0 | 0 |
| covariance/tests/test_covariance.py | 0 | 0 |

Medians in ms. Prepare includes routing and signal extraction
when applicable. Plan, phase and process sum all workers. Signal
and new are overlapping subsets of phase time. Gap is longest
minus shortest worker duration. Warm includes the read.

| Arm | Read | Prepare | Plan | Phase | Signal | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.10 | 0.22 | 7.12 | 7024.98 | 6768.07 | 42.94 | 11349.03 | 877.60 | 4354.91 | 15192.33 |
| bytes | 0.00 | 0.23 | 8.17 | 5582.84 | 5362.62 | 41.47 | 9749.07 | 786.40 | 3772.92 | 3772.92 |
| live | 0.00 | 0.29 | 0.17 | 5591.18 | 5395.31 | 40.85 | 9815.23 | 809.51 | 3756.78 | 3756.78 |
| cold | 0.00 | 0.60 | 0.12 | 4726.83 | 4513.73 | 30.65 | 8775.38 | 4581.59 | 5971.94 | 5971.94 |
| syntax | 0.00 | 10.65 | 0.13 | 4789.45 | 4553.77 | 30.45 | 8901.44 | 4502.42 | 5965.84 | 5965.84 |

Paired median savings and wins out of seven.

| Candidate | Control | Warm | Warm range | Scratch |
|:--|:--|--:|--:|--:|
| syntax | median | -34.14% (0) | -65.71% to -27.18% | 60.92% (7) |
| syntax | bytes | -56.20% (0) | -78.44% to -47.61% | -56.20% (0) |
| syntax | live | -58.78% (0) | -80.45% to -56.61% | -58.78% (0) |
| syntax | cold | 1.91% (5) | -12.65% to 8.64% | 1.91% (5) |

Exploratory live versus median paired warm savings 15.31% in 7/7 wins, range 8.17% to 21.51%.

Exploratory cold versus live paired warm savings -60.19% in 0/7 wins, range -73.82% to -56.36%.

Criterion missed.
