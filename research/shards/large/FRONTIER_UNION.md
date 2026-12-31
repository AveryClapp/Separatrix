# D187 · union prefix shortfall

All 28 jobs matched 4,069 verdicts across 33 files with 308 new IDs. Prior calibration and writing cost 30707.75 ms.

Clock differences over one second retained in all comparisons — none.

Initial assignments in worker order and overlap with frontier. Collection sums workers. Longest is maximum process time. Both are medians in ms.

| Arm | First files | Shared | Collection | Longest |
|:--|:--|--:|--:|--:|
| median | — | — | — | 11431.16 |
| live | `metrics/tests/test_classification.py`, `preprocessing/tests/test_data.py`, `compose/tests/test_column_transformer.py` | 2 | 1508.76 | 10306.06 |
| peak | `feature_selection/tests/test_sequential.py`, `impute/tests/test_impute.py`, `preprocessing/tests/test_data.py` | 2 | 1514.85 | 9863.14 |
| frontier | `preprocessing/tests/test_data.py`, `impute/tests/test_impute.py`, `compose/tests/test_column_transformer.py` | 3 | 1579.04 | 10296.51 |

Signal covers the 1,280 items in frontier’s first three files.

Medians in ms. Prepare includes routing and signal extraction
when applicable. Plan, phase and process sum all workers. Signal
and new are overlapping subsets of phase time. Gap is longest
minus shortest worker duration. Warm includes the read.

| Arm | Read | Prepare | Plan | Phase | Signal | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.72 | 0.84 | 25.81 | 26002.63 | 6436.90 | 1586.02 | 32463.22 | 1401.06 | 11437.37 | 42145.12 |
| live | 0.00 | 0.47 | 0.90 | 24152.99 | 6369.93 | 1376.91 | 29342.73 | 725.26 | 10309.80 | 10309.80 |
| peak | 0.74 | 1.22 | 0.90 | 24130.71 | 6071.63 | 1424.15 | 29562.64 | 22.61 | 9870.76 | 40578.51 |
| frontier | 0.57 | 1.36 | 1.03 | 23987.00 | 6221.63 | 1409.44 | 29442.29 | 765.96 | 10303.16 | 41010.91 |

Paired median savings and wins out of seven.

| Candidate | Control | Warm | Warm range | Scratch |
|:--|:--|--:|--:|--:|
| frontier | median | 10.41% (7) | 9.03% to 13.47% | 2.82% (7) |
| frontier | live | -0.33% (3) | -5.06% to 1.24% | -298.23% (0) |
| frontier | peak | -4.41% (0) | -7.22% to -0.77% | -1.10% (0) |

Frontier criterion missed.

## Exploratory controls and tail diagnosis

Peak warm savings use paired blocks. The last file on the longest
worker is an association. Its rank is one-based in dispatch order.
Earlier files and startup costs may also explain the gap.

Peak versus median saved 14.13% warm (7/7), range 12.00% to 16.27%.

Peak versus live saved 2.52% warm (7/7), range 0.74% to 6.52%.

| Arm | Most frequent final file | Blocks | Rank |
|:--|:--|--:|--:|
| live | `neighbors/tests/test_kd_tree.py` | 6 | 30 |
| peak | `impute/tests/test_base.py` | 4 | 33 |
| frontier | `neighbors/tests/test_kd_tree.py` | 7 | 22 |
