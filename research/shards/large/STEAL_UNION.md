# D186 · union setup stealing

All 42 targets matched 4,069 verdicts. Signal covers 668 items and new covers 308. Hybrid calibration and writing cost 30707.92 ms.

Jobs with clock differences over one second, retained in all comparisons: none.

Number of workers executing at least one marked case, in block
order. Medians in ms for summed live file collection and longest
worker process. Static arms lack file collection telemetry.

| Arm | Workers | Collection | Longest |
|:--|:--|--:|--:|
| median | 3, 3, 3, 3, 3, 3, 3 | — | 11838.24 |
| bytes | 3, 3, 3, 3, 3, 3, 3 | — | 13208.43 |
| live | 3, 3, 3, 3, 3, 3, 3 | 1561.25 | 10455.90 |
| fixed | 1, 1, 1, 1, 1, 1, 1 | 1492.96 | 12646.76 |
| steal | 2, 2, 2, 2, 2, 2, 2 | 1463.06 | 10806.00 |
| spread | 3, 3, 3, 3, 3, 3, 3 | 1589.28 | 10996.78 |

Medians in ms. Prepare includes routing and signal extraction
when applicable. Plan, phase and process sum all workers. Signal
and new are overlapping subsets of phase time. Gap is longest
minus shortest worker duration. Warm includes the read.

| Arm | Read | Prepare | Plan | Phase | Signal | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.58 | 0.86 | 28.35 | 26961.20 | 13306.52 | 1635.61 | 33625.83 | 1404.01 | 11844.64 | 42552.56 |
| bytes | 0.00 | 0.72 | 7.66 | 25426.61 | 10955.10 | 343.32 | 30596.10 | 5828.66 | 13212.57 | 13212.57 |
| live | 0.00 | 0.46 | 0.93 | 25140.63 | 10729.30 | 1403.26 | 30606.28 | 575.05 | 10466.97 | 10466.97 |
| fixed | 0.00 | 1.73 | 0.79 | 24307.13 | 10967.32 | 1496.32 | 29571.76 | 4926.73 | 12651.84 | 12651.84 |
| steal | 0.00 | 1.71 | 1.02 | 25392.72 | 11591.22 | 1479.04 | 30650.07 | 907.54 | 10810.78 | 10810.78 |
| spread | 0.00 | 1.70 | 0.95 | 24813.90 | 12111.89 | 1494.90 | 30250.35 | 1494.11 | 11002.81 | 11002.81 |

Paired median savings and wins out of seven.

| Candidate | Control | Warm | Warm range | Scratch |
|:--|:--|--:|--:|--:|
| steal | median | 8.63% (7) | 6.98% to 10.24% | 74.59% (7) |
| steal | bytes | 17.80% (7) | 15.96% to 19.94% | 17.80% (7) |
| steal | live | -3.94% (0) | -5.68% to -1.61% | -3.94% (0) |
| steal | fixed | 15.08% (7) | 12.94% to 15.94% | 15.08% (7) |
| steal | spread | 0.05% (4) | -1.69% to 3.34% | 0.05% (4) |

Exploratory live bytes versus hybrid warm savings 12.43%, range 9.25% to 13.98%, 7/7 wins.

Steal criterion missed.
