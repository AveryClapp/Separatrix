# D190 · pooled prefix shortfall

All 28 jobs matched 34,671 verdicts across 70 files with 170 new IDs. Prior calibration and writing cost 37441.51 ms.

Clock differences over one second retained in all comparisons — none.

Initial assignments in worker order and overlap with frontier. Collection sums workers. Longest is maximum process time. Both are medians in ms.

| Arm | First files | Shared | Collection | Longest |
|:--|:--|--:|--:|--:|
| median | — | — | — | 9493.19 |
| live | `tests/tools/test_to_datetime.py`, `tests/arithmetic/test_datetime64.py`, `tests/arithmetic/test_timedelta64.py` | 2 | 2341.44 | 9981.48 |
| peak | `tests/arithmetic/test_datetime64.py`, `tests/arithmetic/test_numeric.py`, `tests/dtypes/cast/test_promote.py` | 2 | 2156.56 | 9884.68 |
| frontier | `tests/arithmetic/test_datetime64.py`, `tests/tools/test_to_datetime.py`, `tests/arithmetic/test_numeric.py` | 3 | 2143.45 | 9932.81 |

Signal covers the 16,981 items in frontier’s first three files.

Medians in ms. Prepare includes routing and signal extraction
when applicable. Plan, phase and process sum all workers. Signal
and new are overlapping subsets of phase time. Gap is longest
minus shortest worker duration. Warm includes the read.

| Arm | Read | Prepare | Plan | Phase | Signal | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 5.55 | 6.42 | 203.42 | 14903.86 | 10476.57 | 25.43 | 27990.05 | 191.03 | 9541.81 | 46983.32 |
| live | 0.00 | 0.71 | 3.55 | 14068.69 | 9400.19 | 25.20 | 22707.97 | 3665.13 | 10042.98 | 10042.98 |
| peak | 5.51 | 6.10 | 3.29 | 13416.70 | 9314.71 | 25.35 | 21707.94 | 4045.73 | 9953.27 | 47394.78 |
| frontier | 5.65 | 6.70 | 3.35 | 13337.71 | 9335.86 | 25.29 | 21615.37 | 4089.89 | 10001.16 | 47442.67 |

Paired median savings and wins out of seven.

| Candidate | Control | Warm | Warm range | Scratch |
|:--|:--|--:|--:|--:|
| frontier | median | -5.08% (0) | -5.94% to -0.38% | -1.03% (0) |
| frontier | live | 0.58% (7) | 0.03% to 2.44% | -372.40% (0) |
| frontier | peak | -0.26% (2) | -0.74% to 0.37% | -0.06% (2) |

Frontier criterion missed.

## Exploratory controls and tail diagnosis

Peak warm savings use paired blocks. The last file on the longest
worker is an association. Its rank is one-based in dispatch order.
Earlier files and startup costs may also explain the gap.

Peak versus median saved -4.82% warm (1/7), range -5.38% to 0.36%.

Peak versus live saved 0.96% warm (7/7), range 0.56% to 2.30%.

| Arm | Most frequent final file | Blocks | Rank |
|:--|:--|--:|--:|
| live | `tests/arithmetic/test_datetime64.py` | 7 | 2 |
| peak | `tests/arithmetic/test_datetime64.py` | 7 | 1 |
| frontier | `tests/arithmetic/test_datetime64.py` | 7 | 1 |
