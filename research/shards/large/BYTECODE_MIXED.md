# D125 · mixed bytecode reuse

All 84 jobs reproduced 51,911 target verdicts on three workers. Times are medians in ms. Hybrid is median. Live is robust dispatch.

Wall includes profile read. Pair sums both jobs. Scratch adds
prior calibration and profile writing once. Files and MiB count
bytecode after each job. The off arm never writes.

| Arm | First | Second | Pair | Prior | Scratch | Files 1 | Files 2 | MiB 1 | MiB 2 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| median_off | 16733.71 | 16709.21 | 33442.92 | 44629.78 | 78072.69 | 0 | 0 | 0.00 | 0.00 |
| median_one | 16756.75 | 14284.20 | 31059.87 | 44629.78 | 75689.65 | 948 | 948 | 24.17 | 24.17 |
| median_all | 16707.45 | 14215.87 | 30923.32 | 44629.78 | 75553.09 | 950 | 950 | 24.22 | 24.22 |
| live_off | 12774.69 | 12796.92 | 25571.61 | 11771.57 | 37420.04 | 0 | 0 | 0.00 | 0.00 |
| live_one | 12880.19 | 11792.61 | 24672.80 | 11771.57 | 36513.34 | 824 | 868 | 20.09 | 21.13 |
| live_all | 12936.35 | 11378.43 | 24299.48 | 11771.57 | 36147.91 | 940 | 940 | 24.06 | 24.06 |

Paired median savings for the candidate, with wins out of seven.

| Candidate | Control | First | Second | Pair |
|:--|:--|--:|--:|--:|
| median_one | median_all | 0.11% (4) | 0.87% (6) | 0.41% (6) |
| live_one | live_all | 0.43% (5) | -3.56% (0) | -1.55% (1) |
| median_all | median_off | 0.63% (5) | 14.91% (7) | 7.42% (7) |
| live_all | live_off | -1.15% (2) | 11.36% (7) | 5.09% (7) |
| live_off | median_off | 23.50% (7) | 23.26% (7) | 23.26% (7) |
| live_one | median_one | 22.78% (7) | 16.61% (7) | 19.77% (7) |
| live_all | median_all | 21.91% (7) | 20.39% (7) | 21.14% (7) |

Worker plan and process sum across workers. Phase and residual
use the longest process. Preparation includes publication.

| Arm | Job | Prepare | Plan | Phase | Residual | Process | Read |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_off | 1 | 9.580 | 335.154 | 8235.594 | 8342.038 | 46022.059 | 7.079 |
| median_off | 2 | 9.280 | 337.767 | 8229.817 | 8268.436 | 46043.013 | 7.312 |
| median_one | 1 | 9.577 | 329.676 | 8240.257 | 8318.730 | 46268.811 | 7.119 |
| median_one | 2 | 9.394 | 304.310 | 8096.603 | 5900.133 | 38751.390 | 7.317 |
| median_all | 1 | 9.416 | 332.179 | 8021.794 | 8351.084 | 45999.558 | 7.301 |
| median_all | 2 | 9.454 | 302.815 | 8146.917 | 5958.839 | 38536.433 | 7.896 |
| live_off | 1 | 1.378 | 6.796 | 6472.161 | 6210.128 | 37820.445 | 0.318 |
| live_off | 2 | 1.375 | 7.029 | 6641.515 | 6262.910 | 37898.190 | 0.103 |
| live_one | 1 | 1.348 | 7.159 | 6541.406 | 6253.945 | 38198.387 | 0.109 |
| live_one | 2 | 1.302 | 6.717 | 6518.156 | 5109.650 | 34938.617 | 0.099 |
| live_all | 1 | 1.440 | 6.849 | 6672.002 | 6177.782 | 38365.561 | 0.113 |
| live_all | 2 | 1.346 | 6.368 | 6576.254 | 4767.336 | 33620.854 | 0.099 |
