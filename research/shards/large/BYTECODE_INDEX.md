# D121 · index bytecode reuse

All 84 jobs reproduced 12,447 target verdicts on three workers. Times are medians in ms. Hybrid is median. Live is fixture priority.

Wall includes profile read. Pair sums both jobs. Scratch adds
prior calibration and profile writing once. Files and MiB count
bytecode after each job. The off arm never writes.

| Arm | First | Second | Pair | Prior | Scratch | Files 1 | Files 2 | MiB 1 | MiB 2 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median_off | 3456.67 | 3450.19 | 6933.92 | 13095.52 | 20029.44 | 0 | 0 | 0.00 | 0.00 |
| median_one | 3536.49 | 2360.91 | 5912.11 | 13095.52 | 19007.63 | 821 | 821 | 19.00 | 19.00 |
| median_all | 3622.40 | 2390.07 | 6026.25 | 13095.52 | 19121.77 | 821 | 821 | 19.00 | 19.00 |
| live_off | 2990.03 | 2988.77 | 5984.19 | 0.00 | 5984.19 | 0 | 0 | 0.00 | 0.00 |
| live_one | 3065.52 | 2178.62 | 5263.24 | 0.00 | 5263.24 | 771 | 785 | 17.87 | 18.12 |
| live_all | 3143.18 | 2136.84 | 5281.82 | 0.00 | 5281.82 | 811 | 811 | 18.85 | 18.85 |

Paired median savings for the candidate, with wins out of seven.

| Candidate | Control | First | Second | Pair |
|:--|:--|--:|--:|--:|
| median_one | median_all | 2.16% (7) | 0.18% (4) | 1.84% (5) |
| live_one | live_all | 2.91% (7) | -2.54% (0) | 0.70% (5) |
| median_all | median_off | -4.93% (0) | 30.81% (7) | 13.28% (7) |
| live_all | live_off | -5.33% (0) | 28.57% (7) | 11.55% (7) |
| live_off | median_off | 13.70% (7) | 13.76% (7) | 13.73% (7) |
| live_one | median_one | 13.32% (7) | 7.43% (7) | 11.08% (7) |
| live_all | median_all | 13.03% (7) | 10.45% (7) | 12.09% (7) |

First failed report of either kind and first failed call in ms.
Both include profile read. Scratch adds prior cost to first job.
All jobs preserved 18 failed calls and two setup errors.

| Arm | Any 1 | Any 2 | Call 1 | Call 2 | Scratch any | Scratch call |
|:--|--:|--:|--:|--:|--:|--:|
| median_off | 1716.11 | 1717.78 | 1732.22 | 1728.28 | 14811.63 | 14827.74 |
| median_one | 1724.68 | 661.87 | 1749.57 | 666.41 | 14820.20 | 14845.09 |
| median_all | 1861.47 | 662.17 | 1861.76 | 668.42 | 14956.98 | 14957.28 |
| live_off | 1019.45 | 1016.10 | 1019.45 | 1016.10 | 1019.45 | 1019.45 |
| live_one | 1049.40 | 287.83 | 1049.40 | 287.83 | 1049.40 | 1049.40 |
| live_all | 1168.67 | 285.98 | 1168.67 | 285.98 | 1168.67 | 1168.67 |

Paired time saved to first failed call. Ranges span all seven blocks.

| Candidate | Control | First | Second |
|:--|:--|--:|--:|
| median_one | median_all | 6.44% [3.91%, 9.56%] (7) | -0.19% [-2.80%, 1.01%] (3) |
| live_one | live_all | 10.19% [9.52%, 11.88%] (7) | -1.22% [-3.56%, 5.11%] (2) |
| median_all | median_off | -8.81% [-13.14%, -6.06%] (0) | 61.32% [60.33%, 62.11%] (7) |
| live_all | live_off | -15.04% [-16.58%, -10.39%] (0) | 71.70% [70.87%, 72.37%] (7) |
| live_off | median_off | 40.88% [39.86%, 41.28%] (7) | 41.27% [39.61%, 42.47%] (7) |
| live_one | median_one | 40.34% [38.98%, 41.24%] (7) | 56.88% [56.11%, 58.00%] (7) |
| live_all | median_all | 37.63% [36.90%, 38.60%] (7) | 57.02% [55.61%, 58.15%] (7) |

Worker plan and process sum across workers. Phase and residual
use the longest process. Preparation includes publication.

| Arm | Job | Prepare | Plan | Phase | Residual | Process | Read |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_off | 1 | 1.976 | 92.439 | 888.179 | 2528.885 | 10253.466 | 1.586 |
| median_off | 2 | 2.013 | 91.421 | 884.542 | 2523.110 | 10226.814 | 1.603 |
| median_one | 1 | 1.988 | 94.232 | 899.691 | 2588.826 | 10420.362 | 1.610 |
| median_one | 2 | 2.002 | 65.957 | 848.718 | 1472.379 | 6966.548 | 1.624 |
| median_all | 1 | 1.983 | 90.675 | 884.844 | 2675.207 | 10703.433 | 1.639 |
| median_all | 2 | 2.024 | 66.568 | 848.201 | 1486.985 | 7014.060 | 1.619 |
| live_off | 1 | 8.439 | 3.031 | 744.532 | 2176.646 | 8836.770 | 0.000 |
| live_off | 2 | 8.020 | 3.057 | 698.598 | 2157.829 | 8808.510 | 0.000 |
| live_one | 1 | 8.371 | 3.020 | 759.930 | 2244.196 | 9087.151 | 0.000 |
| live_one | 2 | 7.796 | 3.003 | 820.499 | 1333.161 | 6423.855 | 0.000 |
| live_all | 1 | 8.501 | 2.907 | 778.549 | 2331.061 | 9307.452 | 0.000 |
| live_all | 2 | 7.896 | 2.978 | 965.173 | 1141.050 | 6290.206 | 0.000 |
