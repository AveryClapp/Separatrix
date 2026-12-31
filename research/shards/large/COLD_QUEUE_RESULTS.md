# D182 · cold scikit-learn replication

All 21 jobs matched 3,851 verdicts. No scheduler uses timing history. Signal covers 589 cases and new covers 300.

Medians in ms. Prepare includes routing and signal extraction
when applicable. Plan, phase and process sum all workers. Signal
and new are overlapping subsets of phase time. Gap is longest
minus shortest worker duration. Warm includes the read.

| Arm | Read | Prepare | Plan | Phase | Signal | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| bytes | 0.00 | 0.62 | 8.07 | 19151.95 | 6268.71 | 373.44 | 24212.73 | 5120.30 | 9924.64 | 9924.64 |
| live | 0.00 | 0.41 | 0.71 | 20486.15 | 6449.88 | 1394.45 | 25630.75 | 627.09 | 8785.29 | 8785.29 |
| cold | 0.00 | 1.45 | 0.70 | 19338.38 | 6453.45 | 1439.37 | 24401.24 | 1182.76 | 8781.45 | 8781.45 |

Paired median savings and wins out of seven.

| Candidate | Control | Warm | Warm range | Scratch |
|:--|:--|--:|--:|--:|
| cold | bytes | 11.44% (6) | -45.70% to 13.02% | 11.44% (6) |
| cold | live | -1.82% (3) | -22.74% to 8.02% | -1.82% (3) |
| live | bytes | 9.12% (6) | -18.71% to 15.02% | 9.12% (6) |

Grouping criterion missed.
