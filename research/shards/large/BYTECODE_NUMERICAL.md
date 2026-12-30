# D122 · numerical bytecode reuse

All 84 jobs reproduced 1,531 target verdicts on three workers. Times are medians in ms. Hybrid is median. Live is robust dispatch.

Wall includes profile read. Pair sums both jobs. Scratch adds
prior calibration and profile writing once. Files and MiB count
bytecode after each job. The off arm never writes.

| Arm | First | Second | Pair | Prior | Scratch | Files 1 | Files 2 | MiB 1 | MiB 2 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median_off | 3094.91 | 3102.97 | 6197.88 | 8975.94 | 15173.82 | 0 | 0 | 0.00 | 0.00 |
| median_one | 3111.83 | 2055.41 | 5221.49 | 8975.94 | 14197.42 | 937 | 937 | 22.21 | 22.21 |
| median_all | 3324.27 | 1955.68 | 5374.74 | 8975.94 | 14350.68 | 938 | 938 | 22.22 | 22.22 |
| live_off | 2683.11 | 2671.19 | 5350.19 | 2529.15 | 7845.61 | 0 | 0 | 0.00 | 0.00 |
| live_one | 2857.90 | 1985.80 | 4820.07 | 2529.15 | 7447.44 | 915 | 916 | 21.06 | 21.16 |
| live_all | 2699.10 | 1921.64 | 4620.74 | 2529.15 | 7133.84 | 928 | 928 | 22.06 | 22.06 |

Paired median savings for the candidate, with wins out of seven.

| Candidate | Control | First | Second | Pair |
|:--|:--|--:|--:|--:|
| median_one | median_all | 4.08% (5) | -4.26% (3) | 2.56% (4) |
| live_one | live_all | -3.92% (3) | -4.56% (1) | -5.72% (3) |
| median_all | median_off | -6.63% (0) | 36.15% (7) | 14.40% (7) |
| live_all | live_off | -2.67% (3) | 27.01% (7) | 12.65% (7) |
| live_off | median_off | 12.17% (7) | 16.05% (7) | 14.09% (7) |
| live_one | median_one | 8.38% (7) | 5.58% (6) | 6.69% (7) |
| live_all | median_all | 15.19% (7) | 4.72% (5) | 14.04% (7) |

Worker plan and process sum across workers. Phase and residual
use the longest process. Preparation includes publication.

| Arm | Job | Prepare | Plan | Phase | Residual | Process | Read |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_off | 1 | 0.336 | 37.808 | 1502.632 | 1609.766 | 8965.632 | 0.234 |
| median_off | 2 | 0.356 | 37.721 | 1498.558 | 1612.836 | 8978.716 | 0.226 |
| median_one | 1 | 0.335 | 41.537 | 1408.252 | 1813.177 | 9132.141 | 0.233 |
| median_one | 2 | 0.365 | 12.359 | 1470.786 | 576.499 | 5852.157 | 0.225 |
| median_all | 1 | 0.329 | 36.999 | 1516.607 | 1789.000 | 9621.715 | 0.232 |
| median_all | 2 | 0.346 | 13.043 | 1380.801 | 567.683 | 5584.110 | 0.219 |
| live_off | 1 | 0.281 | 0.319 | 1297.949 | 1417.735 | 8022.683 | 0.059 |
| live_off | 2 | 0.287 | 0.320 | 1327.842 | 1406.876 | 7981.010 | 0.054 |
| live_one | 1 | 0.267 | 0.342 | 1609.006 | 1226.784 | 8323.924 | 0.059 |
| live_one | 2 | 0.285 | 0.322 | 1584.624 | 399.676 | 5782.487 | 0.056 |
| live_all | 1 | 0.258 | 0.314 | 1170.033 | 1558.880 | 8045.942 | 0.060 |
| live_all | 2 | 0.290 | 0.317 | 1403.992 | 532.805 | 5597.738 | 0.057 |
