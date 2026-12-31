# D184 · latest setup stealing

All 42 targets matched 3,851 verdicts. Signal covers 589 items and new covers 300. Hybrid calibration and writing cost 26514.58 ms.

Jobs with clock differences over one second, retained in all comparisons: none.

Number of workers executing at least one marked case, in block
order. Medians in ms for summed live file collection and longest
worker process. Static arms lack file collection telemetry.

| Arm | Workers | Collection | Longest |
|:--|:--|--:|--:|
| median | 3, 3, 3, 3, 3, 3, 3 | — | 9895.74 |
| bytes | 3, 3, 3, 3, 3, 3, 3 | — | 10225.50 |
| live | 2, 2, 3, 2, 3, 2, 3 | 1458.63 | 8959.68 |
| fixed | 1, 1, 1, 1, 1, 1, 1 | 1392.79 | 9039.21 |
| steal | 1, 1, 1, 1, 1, 1, 1 | 1389.87 | 9045.70 |
| spread | 3, 3, 3, 3, 3, 3, 3 | 1457.20 | 9117.61 |

Medians in ms. Prepare includes routing and signal extraction
when applicable. Plan, phase and process sum all workers. Signal
and new are overlapping subsets of phase time. Gap is longest
minus shortest worker duration. Warm includes the read.

| Arm | Read | Prepare | Plan | Phase | Signal | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.87 | 0.80 | 26.41 | 21716.71 | 7861.35 | 2662.77 | 28957.18 | 656.76 | 9903.69 | 36418.28 |
| bytes | 0.00 | 0.65 | 7.93 | 19855.70 | 6469.73 | 392.01 | 24988.48 | 5407.36 | 10229.73 | 10229.73 |
| live | 0.00 | 0.42 | 0.81 | 20408.80 | 6862.59 | 1484.92 | 25857.81 | 911.48 | 8963.48 | 8963.48 |
| fixed | 0.00 | 1.44 | 0.76 | 20048.85 | 6661.53 | 1516.13 | 25101.90 | 1207.35 | 9044.72 | 9044.72 |
| steal | 0.00 | 1.49 | 0.84 | 19714.65 | 6680.97 | 1527.60 | 24984.27 | 1137.30 | 9051.27 | 9051.27 |
| spread | 0.00 | 1.47 | 0.83 | 19048.04 | 6734.87 | 381.76 | 24534.26 | 1553.54 | 9124.09 | 9124.09 |

Paired median savings and wins out of seven.

| Candidate | Control | Warm | Warm range | Scratch |
|:--|:--|--:|--:|--:|
| steal | median | 7.89% (6) | -0.80% to 20.94% | 75.18% (7) |
| steal | bytes | 8.51% (6) | -2.99% to 21.53% | 8.51% (6) |
| steal | live | -1.56% (1) | -5.57% to 16.81% | -1.56% (1) |
| steal | fixed | -0.07% (3) | -6.05% to 6.75% | -0.07% (3) |
| steal | spread | 0.97% (5) | -9.18% to 7.51% | 0.97% (5) |

Exploratory live bytes versus hybrid warm savings 8.60%, range 1.78% to 11.28%, 7/7 wins.

Steal criterion missed.
