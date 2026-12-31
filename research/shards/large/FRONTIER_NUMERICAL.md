# D189 · numerical prefix shortfall

All 28 jobs matched 1,531 verdicts across 12 files with 383 new IDs. Prior calibration and writing cost 8976.25 ms.

Clock differences over one second retained in all comparisons — none.

Initial assignments in worker order and overlap with frontier. Collection sums workers. Longest is maximum process time. Both are medians in ms.

| Arm | First files | Shared | Collection | Longest |
|:--|:--|--:|--:|--:|
| median | — | — | — | 2601.89 |
| live | `interpolate/tests/test_bsplines.py`, `interpolate/tests/test_interpolate.py`, `interpolate/tests/test_rgi.py` | 3 | 1529.74 | 2414.35 |
| peak | `interpolate/tests/test_bsplines.py`, `interpolate/tests/test_rgi.py`, `integrate/tests/test_tanhsinh.py` | 2 | 1518.85 | 2270.63 |
| frontier | `interpolate/tests/test_bsplines.py`, `interpolate/tests/test_rgi.py`, `interpolate/tests/test_interpolate.py` | 3 | 1502.25 | 2336.53 |

Signal covers the 885 items in frontier’s first three files.

Medians in ms. Prepare includes routing and signal extraction
when applicable. Plan, phase and process sum all workers. Signal
and new are overlapping subsets of phase time. Gap is longest
minus shortest worker duration. Warm includes the read.

| Arm | Read | Prepare | Plan | Phase | Signal | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.19 | 0.35 | 11.90 | 3653.58 | 2459.42 | 380.16 | 7499.45 | 157.59 | 2604.19 | 11580.44 |
| live | 0.00 | 0.30 | 0.33 | 3823.64 | 2416.56 | 375.85 | 6616.29 | 302.06 | 2416.69 | 2416.69 |
| peak | 0.24 | 0.55 | 0.30 | 3869.95 | 2595.46 | 427.56 | 6760.63 | 12.83 | 2273.34 | 11249.59 |
| frontier | 0.24 | 0.58 | 0.33 | 3921.37 | 2461.48 | 377.50 | 6716.39 | 143.17 | 2339.08 | 11315.33 |

Paired median savings and wins out of seven.

| Candidate | Control | Warm | Warm range | Scratch |
|:--|:--|--:|--:|--:|
| frontier | median | 11.54% (7) | 8.15% to 15.03% | 2.59% (7) |
| frontier | live | 3.29% (7) | 1.80% to 8.38% | -369.63% (0) |
| frontier | peak | -4.33% (0) | -9.12% to -2.51% | -0.88% (0) |

Frontier criterion missed.

## Exploratory controls and tail diagnosis

Peak warm savings use paired blocks. The last file on the longest
worker is an association. Its rank is one-based in dispatch order.
Earlier files and startup costs may also explain the gap.

Peak versus median saved 16.37% warm (7/7), range 11.87% to 20.50%.

Peak versus live saved 9.71% warm (7/7), range 5.17% to 11.89%.

| Arm | Most frequent final file | Blocks | Rank |
|:--|:--|--:|--:|
| live | `interpolate/tests/test_bary_rational.py` | 7 | 8 |
| peak | `interpolate/tests/test_polyint.py` | 2 | 6 |
| frontier | `interpolate/tests/test_bary_rational.py` | 7 | 6 |
