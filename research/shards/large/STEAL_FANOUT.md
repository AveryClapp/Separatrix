# D183 · fanout setup stealing

All 42 targets matched 218 verdicts. Signal covers 79 items and new covers 8. Hybrid calibration and writing cost 10837.43 ms.

Jobs with clock differences over one second, retained in all comparisons: none.

Number of workers executing at least one marked case, in block
order. Medians in ms for summed live file collection and longest
worker process. Static arms lack file collection telemetry.

| Arm | Workers | Collection | Longest |
|:--|:--|--:|--:|
| median | 3, 3, 3, 3, 3, 3, 3 | — | 4490.30 |
| bytes | 3, 3, 3, 3, 3, 3, 3 | — | 3928.91 |
| live | 3, 3, 3, 3, 3, 3, 3 | 723.02 | 4034.06 |
| fixed | 1, 1, 1, 1, 1, 1, 1 | 734.24 | 6393.38 |
| steal | 3, 3, 3, 3, 3, 3, 3 | 706.14 | 3954.06 |
| spread | 3, 3, 3, 3, 3, 3, 3 | 728.94 | 3809.12 |

Medians in ms. Prepare includes routing and signal extraction
when applicable. Plan, phase and process sum all workers. Signal
and new are overlapping subsets of phase time. Gap is longest
minus shortest worker duration. Warm includes the read.

| Arm | Read | Prepare | Plan | Phase | Signal | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.40 | 0.23 | 8.26 | 7199.81 | 7049.73 | 38.26 | 11705.87 | 925.27 | 4491.44 | 15328.87 |
| bytes | 0.00 | 0.23 | 10.21 | 5951.02 | 5811.40 | 42.66 | 10214.37 | 869.77 | 3930.10 | 3930.10 |
| live | 0.00 | 0.38 | 0.19 | 6125.03 | 5989.07 | 44.75 | 10509.84 | 918.63 | 4036.72 | 4036.72 |
| fixed | 0.00 | 0.65 | 0.12 | 5040.24 | 4897.20 | 31.78 | 9283.19 | 4884.16 | 6395.11 | 6395.11 |
| steal | 0.00 | 0.74 | 0.22 | 5777.87 | 5611.78 | 37.78 | 10089.60 | 1156.50 | 3955.96 | 3955.96 |
| spread | 0.00 | 0.60 | 0.23 | 5730.52 | 5589.47 | 41.26 | 10083.71 | 676.35 | 3810.74 | 3810.74 |

Paired median savings and wins out of seven.

| Candidate | Control | Warm | Warm range | Scratch |
|:--|:--|--:|--:|--:|
| steal | median | 11.06% (6) | -8.70% to 19.17% | 74.49% (7) |
| steal | bytes | 1.45% (4) | -20.17% to 7.15% | 1.45% (4) |
| steal | live | 3.95% (4) | -20.68% to 14.76% | 3.95% (4) |
| steal | fixed | 39.60% (7) | 25.07% to 41.87% | 39.60% (7) |
| steal | spread | -5.02% (1) | -25.71% to 6.04% | -5.02% (1) |

Exploratory live bytes versus hybrid warm savings 9.92%, range -5.35% to 23.17%, 5/7 wins.

Steal criterion missed.
