# D193 · optimize prefix shortfall

All 28 jobs matched 1,301 verdicts across 19 files with 1 new ID. Prior calibration and writing cost 33376.42 ms.

Clock differences over one second retained in all comparisons — none.

Initial assignments in worker order and overlap with frontier. Collection sums workers. Longest is maximum process time. Both are medians in ms.

| Arm | First files | Shared | Collection | Longest |
|:--|:--|--:|--:|--:|
| median | — | — | — | 5725.64 |
| live | `optimize/tests/test_minpack.py`, `optimize/tests/test_chandrupatla.py`, `optimize/tests/test_least_squares.py` | 2 | 1801.86 | 6953.88 |
| peak | `optimize/tests/test_least_squares.py`, `optimize/tests/test__numdiff.py`, `optimize/tests/test_lsq_linear.py` | 2 | 1487.05 | 7070.61 |
| frontier | `optimize/tests/test_least_squares.py`, `optimize/tests/test__numdiff.py`, `optimize/tests/test_chandrupatla.py` | 3 | 1518.64 | 7311.97 |

Signal covers the 297 items in frontier’s first three files.

Medians in ms. Prepare includes routing and signal extraction
when applicable. Plan, phase and process sum all workers. Signal
and new are overlapping subsets of phase time. Gap is longest
minus shortest worker duration. Warm includes the read.

| Arm | Read | Prepare | Plan | Phase | Signal | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.24 | 0.37 | 15.33 | 10951.34 | 9206.78 | 3.07 | 14741.06 | 2293.96 | 5729.10 | 39105.52 |
| live | 0.00 | 0.35 | 0.53 | 10713.55 | 8937.81 | 3.85 | 13794.86 | 3823.27 | 6957.73 | 6957.73 |
| peak | 0.26 | 0.63 | 0.43 | 10927.48 | 9115.58 | 4.50 | 13626.40 | 3798.69 | 7072.77 | 40449.18 |
| frontier | 0.25 | 0.68 | 0.49 | 11255.96 | 9318.15 | 4.48 | 14078.84 | 3776.09 | 7314.25 | 40690.66 |

Paired median savings and wins out of seven.

| Candidate | Control | Warm | Warm range | Scratch |
|:--|:--|--:|--:|--:|
| frontier | median | -22.27% (1) | -33.55% to 17.75% | -3.31% (1) |
| frontier | live | 1.01% (4) | -12.37% to 16.19% | -488.26% (0) |
| frontier | peak | -0.82% (3) | -12.33% to 14.40% | -0.14% (3) |

Frontier criterion missed.

Prospective peak comparisons use the same controls and thresholds.

Peak versus median saved -19.52% warm (1/7), range -42.83% to 14.80%, and -2.86% from scratch (1/7).

Peak versus live saved 2.09% warm (6/7), range -5.67% to 6.79%, and -476.35% from scratch (0/7).

Peak versus frontier saved 0.82% warm (4/7), range -16.82% to 10.98%, and 0.14% from scratch (4/7).

Peak criterion missed.

## Exploratory controls and tail diagnosis

Peak warm savings use paired blocks. The last file on the longest
worker is an association. Its rank is one-based in dispatch order.
Earlier files and startup costs may also explain the gap.

| Arm | Most frequent final file | Blocks | Rank |
|:--|:--|--:|--:|
| live | `optimize/tests/test_least_squares.py` | 7 | 3 |
| peak | `optimize/tests/test_least_squares.py` | 7 | 1 |
| frontier | `optimize/tests/test_least_squares.py` | 7 | 1 |
