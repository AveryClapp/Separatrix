# D194 · uncertainty-aware width on pooled

All 28 jobs matched 34,671 verdicts including 170 new IDs. Calibration and writing cost 37445.18 ms.

Clock differences over one second retained in all comparisons — none.

Signal covers 12,871 items in `tests/arithmetic/test_datetime64.py`. Chosen width 2.

| Width | Worst normalized bound |
|--:|--:|
| 1 | 1.4616 |
| 2 | 1.1867 |
| 3 | 1.3735 |

Median summed collection and longest worker in ms. Static hybrid lacks collection telemetry.

| Arm | Collection | Longest |
|:--|--:|--:|
| median | — | 10920.85 |
| whole | 2426.32 | 10073.29 |
| three | 2984.72 | 8351.45 |
| adaptive | 3057.37 | 8804.51 |

Medians in ms. Prepare includes routing and signal extraction
when applicable. Plan, phase and process sum all workers. Signal
and new are overlapping subsets of phase time. Gap is longest
minus shortest worker duration. Warm includes the read.

| Arm | Read | Prepare | Plan | Phase | Signal | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 5.90 | 6.73 | 225.03 | 16611.39 | 9768.39 | 32.41 | 30959.41 | 794.42 | 10962.46 | 48407.64 |
| whole | 5.83 | 6.16 | 3.44 | 14113.39 | 7883.91 | 39.72 | 22886.15 | 3743.12 | 10141.12 | 47586.29 |
| three | 5.74 | 5.97 | 4.34 | 15001.40 | 8620.58 | 37.65 | 24931.45 | 64.73 | 8404.07 | 45849.25 |
| adaptive | 5.96 | 12.57 | 4.39 | 15756.26 | 9378.81 | 32.29 | 26116.24 | 134.02 | 8867.95 | 46313.13 |

Paired median savings and wins out of seven.

| Candidate | Control | Warm | Warm range | Scratch |
|:--|:--|--:|--:|--:|
| adaptive | median | 16.99% (5) | -2.76% to 24.43% | 3.86% (5) |
| adaptive | whole | 14.46% (6) | -11.40% to 20.27% | 3.08% (6) |
| adaptive | three | -5.52% (1) | -26.29% to 5.51% | -1.01% (1) |

Adaptive criterion missed.
