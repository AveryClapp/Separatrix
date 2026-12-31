# D192 · pandas Index failure feedback

All 28 jobs matched 12,447 verdicts with 18 failed calls and 2 setup errors each. Calibration and writing cost 13095.64 ms.

Clock differences over one second retained in all comparisons — none.

Median coordinator receipt times in ms, including profile read.
Either includes setup errors. Scratch adds calibration to call.
First files follow fixture priority.

| Arm | Call | Either | Scratch | First files |
|:--|--:|--:|--:|:--|
| median | 1498.81 | 1498.81 | 14594.45 | — |
| live | 745.25 | 745.25 | 745.25 | `tests/indexes/test_base.py`, `tests/indexes/datetimelike_/test_sort_values.py`, `tests/indexes/datetimelike_/test_value_counts.py` |
| peak | 754.09 | 754.09 | 13849.73 | `tests/indexes/test_base.py`, `tests/indexes/datetimelike_/test_sort_values.py`, `tests/indexes/datetimelike_/test_value_counts.py` |
| frontier | 747.93 | 747.93 | 13843.57 | `tests/indexes/test_base.py`, `tests/indexes/datetimelike_/test_sort_values.py`, `tests/indexes/datetimelike_/test_value_counts.py` |

Signal covers failed calls and setup errors. All IDs were present in calibration.

Medians in ms. Prepare includes routing and signal extraction
when applicable. Plan, phase and process sum all workers. Signal
and new are overlapping subsets of phase time. Gap is longest
minus shortest worker duration. Warm includes the read.

| Arm | Read | Prepare | Plan | Phase | Signal | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 1.77 | 1.99 | 72.27 | 2978.81 | 5.73 | 0.00 | 9979.85 | 74.31 | 3395.81 | 16491.45 |
| live | 0.00 | 7.84 | 3.21 | 2657.08 | 8.03 | 0.00 | 8248.32 | 33.72 | 2784.47 | 2784.47 |
| peak | 1.96 | 10.23 | 3.11 | 2730.15 | 8.09 | 0.00 | 8622.46 | 26.33 | 2920.54 | 16016.18 |
| frontier | 1.96 | 10.54 | 3.28 | 2696.33 | 7.60 | 0.00 | 8390.41 | 29.92 | 2847.08 | 15942.72 |

Paired median savings and wins out of seven.

| Candidate | Control | Warm | Warm range | Scratch |
|:--|:--|--:|--:|--:|
| frontier wall | median | 17.99% (7) | 10.10% to 27.78% | 3.70% (7) |
| frontier wall | live | -0.95% (1) | -4.95% to 11.59% | -470.33% (0) |
| frontier wall | peak | 0.01% (4) | -3.18% to 10.86% | 0.00% (4) |
| frontier call | median | 50.64% (7) | 49.25% to 58.27% | 5.20% (7) |
| frontier call | live | -0.25% (3) | -1.27% to 10.46% | -1758.49% (0) |
| frontier call | peak | 0.82% (5) | -11.40% to 13.13% | 0.04% (5) |

Joint criterion missed.
