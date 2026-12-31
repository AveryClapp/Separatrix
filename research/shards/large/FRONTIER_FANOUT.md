# D191 · fanout prefix shortfall

All 28 jobs matched 218 verdicts across 8 files with 8 new IDs. Prior calibration and writing cost 10837.42 ms.

Clock differences over one second retained in all comparisons — none.

Initial assignments in worker order and overlap with frontier. Collection sums workers. Longest is maximum process time. Both are medians in ms.

| Arm | First files | Shared | Collection | Longest |
|:--|:--|--:|--:|--:|
| median | — | — | — | 4661.83 |
| live | `cluster/tests/test_dbscan.py`, `covariance/tests/test_covariance.py`, `cluster/tests/test_affinity_propagation.py` | 0 | 685.93 | 3836.16 |
| peak | `cluster/tests/test_mean_shift.py`, `manifold/tests/test_mds.py`, `neighbors/tests/test_kd_tree.py` | 2 | 759.18 | 3878.95 |
| frontier | `manifold/tests/test_mds.py`, `cluster/tests/test_mean_shift.py`, `covariance/tests/test_graphical_lasso.py` | 3 | 738.43 | 3826.42 |

Signal covers the 66 items in frontier’s first three files.

Medians in ms. Prepare includes routing and signal extraction
when applicable. Plan, phase and process sum all workers. Signal
and new are overlapping subsets of phase time. Gap is longest
minus shortest worker duration. Warm includes the read.

| Arm | Read | Prepare | Plan | Phase | Signal | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.08 | 0.23 | 7.98 | 7408.97 | 4208.71 | 40.96 | 12052.66 | 915.67 | 4663.11 | 15500.53 |
| live | 0.00 | 0.31 | 0.17 | 5733.67 | 4136.91 | 42.07 | 9989.06 | 859.09 | 3838.38 | 3838.38 |
| peak | 0.09 | 0.39 | 0.20 | 5891.75 | 4270.90 | 42.57 | 10420.50 | 616.88 | 3880.25 | 14717.67 |
| frontier | 0.08 | 0.38 | 0.19 | 5732.22 | 4150.44 | 43.09 | 10175.38 | 663.59 | 3827.69 | 14665.12 |

Paired median savings and wins out of seven.

| Candidate | Control | Warm | Warm range | Scratch |
|:--|:--|--:|--:|--:|
| frontier | median | 12.41% (7) | 7.93% to 31.51% | 3.80% (7) |
| frontier | live | 0.28% (4) | -5.35% to 9.74% | -281.51% (0) |
| frontier | peak | -0.61% (3) | -7.92% to 5.09% | -0.16% (3) |

Frontier criterion missed.

## Exploratory controls and tail diagnosis

Peak warm savings use paired blocks. The last file on the longest
worker is an association. Its rank is one-based in dispatch order.
Earlier files and startup costs may also explain the gap.

Peak versus median saved 15.69% warm (7/7), range 8.89% to 30.57%.

Peak versus live saved 1.14% warm (4/7), range -3.20% to 15.19%.

| Arm | Most frequent final file | Blocks | Rank |
|:--|:--|--:|--:|
| live | `cluster/tests/test_mean_shift.py` | 7 | 6 |
| peak | `cluster/tests/test_mean_shift.py` | 7 | 1 |
| frontier | `cluster/tests/test_mean_shift.py` | 7 | 2 |
