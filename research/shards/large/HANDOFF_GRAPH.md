# D128 · graph bytecode writer handoff

All 56 jobs reproduced 2,244 target verdicts on three workers. Times are medians in ms. Hybrid is median. Live is robust dispatch.

Wall includes profile read. Pair sums both jobs. Scratch adds
prior calibration and profile writing once. Files and MiB count
bytecode after each job. Switch enables all writers at session start.

| Arm | First | Second | Pair | Prior | Scratch | Files 1 | Files 2 | MiB 1 | MiB 2 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| live_switch | 2831.08 | 1483.82 | 4312.03 | 2478.55 | 6855.83 | 1409 | 1409 | 32.83 | 32.83 |
| live_one | 2845.93 | 1867.69 | 4812.80 | 2478.55 | 7330.66 | 1067 | 1087 | 22.36 | 22.97 |
| live_all | 2949.82 | 1494.53 | 4444.35 | 2478.55 | 6992.17 | 1408 | 1408 | 32.82 | 32.82 |
| median_all | 4257.96 | 1972.54 | 6254.14 | 7689.61 | 13943.75 | 1419 | 1419 | 33.02 | 33.02 |

Paired median savings for the candidate, with wins out of seven.

| Candidate | Control | First | Second | Pair |
|:--|:--|--:|--:|--:|
| live_switch | live_one | 3.18% (6) | 20.09% (7) | 9.84% (7) |
| live_switch | live_all | 4.34% (7) | 0.03% (5) | 3.12% (7) |
| live_switch | median_all | 33.76% (7) | 26.12% (7) | 31.28% (7) |
| live_all | median_all | 30.83% (7) | 25.30% (7) | 29.03% (7) |

Panel criterion met.

Worker plan and process sum across workers. Phase and residual
use the longest process. Preparation includes publication.

| Arm | Job | Prepare | Plan | Phase | Residual | Process | Read |
|:--|--:|--:|--:|--:|--:|--:|--:|
| live_switch | 1 | 0.627 | 1.045 | 1156.568 | 1647.214 | 8428.461 | 0.083 |
| live_switch | 2 | 0.646 | 0.983 | 843.860 | 646.787 | 4413.009 | 0.071 |
| live_one | 1 | 0.651 | 1.143 | 1157.821 | 1765.929 | 8474.591 | 0.077 |
| live_one | 2 | 0.646 | 1.081 | 997.309 | 864.705 | 5537.645 | 0.068 |
| live_all | 1 | 0.639 | 1.065 | 1199.470 | 1805.577 | 8790.409 | 0.077 |
| live_all | 2 | 0.645 | 0.978 | 810.990 | 679.867 | 4423.720 | 0.070 |
| median_all | 1 | 0.446 | 44.830 | 1981.127 | 2174.630 | 12026.502 | 0.346 |
| median_all | 2 | 0.461 | 19.707 | 1448.955 | 522.116 | 5248.883 | 0.322 |
