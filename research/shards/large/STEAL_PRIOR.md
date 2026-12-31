# D185 · prior setup stealing

All 42 targets matched 3,863 verdicts. Signal covers 831 items and new covers 710. Hybrid calibration and writing cost 26660.46 ms.

Jobs with clock differences over one second, retained in all comparisons: none.

Number of workers executing at least one marked case, in block
order. Medians in ms for summed live file collection and longest
worker process. Static arms lack file collection telemetry.

| Arm | Workers | Collection | Longest |
|:--|:--|--:|--:|
| median | 3, 3, 3, 3, 3, 3, 3 | — | 9467.84 |
| bytes | 3, 3, 3, 3, 3, 3, 3 | — | 9159.79 |
| live | 3, 3, 3, 3, 3, 3, 3 | 1343.40 | 7400.89 |
| fixed | 1, 1, 1, 1, 1, 1, 1 | 1323.36 | 7504.60 |
| steal | 1, 1, 1, 1, 1, 1, 1 | 1325.74 | 7544.76 |
| spread | 3, 3, 3, 3, 3, 3, 3 | 1383.71 | 8123.61 |

Medians in ms. Prepare includes routing and signal extraction
when applicable. Plan, phase and process sum all workers. Signal
and new are overlapping subsets of phase time. Gap is longest
minus shortest worker duration. Warm includes the read.

| Arm | Read | Prepare | Plan | Phase | Signal | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.48 | 0.69 | 25.60 | 20078.94 | 7936.95 | 1167.38 | 26474.12 | 1593.51 | 9472.19 | 36132.65 |
| bytes | 0.00 | 0.62 | 6.87 | 18917.43 | 5587.51 | 1158.30 | 23663.86 | 2124.28 | 9164.01 | 9164.01 |
| live | 0.00 | 0.40 | 0.70 | 16588.35 | 5542.76 | 1141.23 | 21446.93 | 650.99 | 7406.37 | 7406.37 |
| fixed | 0.00 | 1.39 | 0.66 | 16662.78 | 5559.43 | 1128.85 | 21417.47 | 601.22 | 7512.67 | 7512.67 |
| steal | 0.00 | 1.44 | 0.83 | 16867.48 | 5558.49 | 1122.65 | 21601.23 | 899.86 | 7549.98 | 7549.98 |
| spread | 0.00 | 1.36 | 0.79 | 17272.16 | 6745.12 | 1139.64 | 22113.74 | 1226.53 | 8129.38 | 8129.38 |

Paired median savings and wins out of seven.

| Candidate | Control | Warm | Warm range | Scratch |
|:--|:--|--:|--:|--:|
| steal | median | 19.94% (7) | 2.09% to 22.45% | 79.03% (7) |
| steal | bytes | 17.61% (6) | -10.11% to 19.37% | 17.61% (6) |
| steal | live | -2.07% (2) | -12.08% to 9.48% | -2.07% (2) |
| steal | fixed | -0.44% (2) | -18.32% to 0.03% | -0.44% (2) |
| steal | spread | 7.49% (6) | -21.93% to 21.43% | 7.49% (6) |

Exploratory live bytes versus hybrid warm savings 20.80%, range 12.59% to 22.92%, 7/7 wins.

Steal criterion missed.
