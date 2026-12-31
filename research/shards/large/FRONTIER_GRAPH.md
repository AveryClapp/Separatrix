# D188 · graph prefix shortfall

All 28 jobs matched 2,244 verdicts across 65 files with 42 new IDs. Prior calibration and writing cost 7690.10 ms.

Clock differences over one second retained in all comparisons — none.

Initial assignments in worker order and overlap with frontier. Collection sums workers. Longest is maximum process time. Both are medians in ms.

| Arm | First files | Shared | Collection | Longest |
|:--|:--|--:|--:|--:|
| median | — | — | — | 3453.16 |
| live | `classes/tests/test_reportviews.py`, `algorithms/shortest_paths/tests/test_weighted.py`, `classes/tests/test_function.py` | 0 | 1390.05 | 2403.43 |
| peak | `algorithms/tree/tests/test_branchings.py`, `algorithms/assortativity/tests/test_correlation.py`, `classes/tests/test_special.py` | 2 | 1392.37 | 2425.27 |
| frontier | `algorithms/tree/tests/test_branchings.py`, `algorithms/centrality/tests/test_current_flow_betweenness_centrality.py`, `algorithms/assortativity/tests/test_correlation.py` | 3 | 1320.21 | 2413.46 |

Signal covers the 72 items in frontier’s first three files.

Medians in ms. Prepare includes routing and signal extraction
when applicable. Plan, phase and process sum all workers. Signal
and new are overlapping subsets of phase time. Gap is longest
minus shortest worker duration. Warm includes the read.

| Arm | Read | Prepare | Plan | Phase | Signal | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.35 | 0.50 | 17.91 | 4654.30 | 3094.90 | 20.07 | 9702.01 | 613.94 | 3457.51 | 11147.62 |
| live | 0.00 | 0.65 | 1.20 | 3377.82 | 1806.35 | 19.57 | 7155.12 | 29.66 | 2406.87 | 2406.87 |
| peak | 0.33 | 1.19 | 1.09 | 3401.22 | 2091.36 | 18.07 | 7218.23 | 32.68 | 2429.64 | 10119.74 |
| frontier | 0.35 | 1.70 | 1.21 | 3421.76 | 2075.06 | 19.24 | 7192.75 | 31.78 | 2418.15 | 10108.26 |

Paired median savings and wins out of seven.

| Candidate | Control | Warm | Warm range | Scratch |
|:--|:--|--:|--:|--:|
| frontier | median | 30.17% (7) | 28.92% to 31.46% | 9.35% (7) |
| frontier | live | 0.02% (4) | -5.12% to 2.81% | -320.64% (0) |
| frontier | peak | 0.62% (5) | -4.28% to 3.39% | 0.15% (5) |

Frontier criterion missed.

## Exploratory controls and tail diagnosis

Peak warm savings use paired blocks. The last file on the longest
worker is an association. Its rank is one-based in dispatch order.
Earlier files and startup costs may also explain the gap.

Peak versus median saved 30.00% warm (7/7), range 29.06% to 31.84%.

Peak versus live saved -0.81% warm (2/7), range -3.06% to 2.58%.

| Arm | Most frequent final file | Blocks | Rank |
|:--|:--|--:|--:|
| live | `classes/tests/test_graph_historical.py` | 2 | 65 |
| peak | `algorithms/operators/tests/test_unary.py` | 3 | 65 |
| frontier | `algorithms/operators/tests/test_unary.py` | 3 | 64 |
