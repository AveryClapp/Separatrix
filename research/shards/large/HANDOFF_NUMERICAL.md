# D127 · numerical bytecode writer handoff

All 56 jobs reproduced 1,531 target verdicts on three workers. Times are medians in ms. Hybrid is median. Live is robust dispatch.

Wall includes profile read. Pair sums both jobs. Scratch adds
prior calibration and profile writing once. Files and MiB count
bytecode after each job. Switch enables all writers at session start.

| Arm | First | Second | Pair | Prior | Scratch | Files 1 | Files 2 | MiB 1 | MiB 2 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| live_switch | 2595.34 | 1880.35 | 4427.56 | 2529.15 | 6993.12 | 929 | 929 | 22.06 | 22.06 |
| live_one | 2788.86 | 1860.80 | 4590.48 | 2529.15 | 7196.77 | 914 | 915 | 21.06 | 21.15 |
| live_all | 2613.86 | 1859.33 | 4519.98 | 2529.15 | 7019.48 | 928 | 928 | 22.06 | 22.06 |
| median_all | 3134.62 | 1993.32 | 5127.94 | 8975.94 | 14103.87 | 938 | 938 | 22.22 | 22.22 |

Paired median savings for the candidate, with wins out of seven.

| Candidate | Control | First | Second | Pair |
|:--|:--|--:|--:|--:|
| live_switch | live_one | 6.94% (6) | 1.02% (5) | 4.52% (7) |
| live_switch | live_all | 2.83% (5) | -0.11% (3) | 0.87% (4) |
| live_switch | median_all | 17.86% (7) | 6.35% (7) | 13.66% (7) |
| live_all | median_all | 16.20% (7) | 6.46% (7) | 10.97% (7) |

Panel criterion met.

Worker plan and process sum across workers. Phase and residual
use the longest process. Preparation includes publication.

| Arm | Job | Prepare | Plan | Phase | Residual | Process | Read |
|:--|--:|--:|--:|--:|--:|--:|--:|
| live_switch | 1 | 0.270 | 0.313 | 1175.496 | 1420.454 | 7689.478 | 0.063 |
| live_switch | 2 | 0.267 | 0.307 | 1380.852 | 523.052 | 5492.287 | 0.055 |
| live_one | 1 | 0.312 | 0.317 | 1572.963 | 1194.769 | 7929.493 | 0.065 |
| live_one | 2 | 0.274 | 0.308 | 1447.584 | 382.435 | 5429.759 | 0.055 |
| live_all | 1 | 0.259 | 0.308 | 1112.630 | 1498.702 | 7798.721 | 0.054 |
| live_all | 2 | 0.279 | 0.303 | 1367.990 | 522.606 | 5362.835 | 0.060 |
| median_all | 1 | 0.336 | 38.715 | 1386.289 | 1734.700 | 9037.385 | 0.230 |
| median_all | 2 | 0.341 | 11.727 | 1426.281 | 551.046 | 5647.217 | 0.218 |
