# D126 · index bytecode writer handoff

All 56 jobs reproduced 12,447 target verdicts on three workers. Times are medians in ms. Hybrid is median. Live is fixture priority.

Wall includes profile read. Pair sums both jobs. Scratch adds
prior calibration and profile writing once. Files and MiB count
bytecode after each job. Switch enables all writers at session start.

| Arm | First | Second | Pair | Prior | Scratch | Files 1 | Files 2 | MiB 1 | MiB 2 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| live_switch | 3087.54 | 2158.90 | 5246.45 | 0.00 | 5246.45 | 812 | 812 | 18.85 | 18.85 |
| live_one | 3111.65 | 2221.17 | 5332.82 | 0.00 | 5332.82 | 774 | 784 | 17.87 | 18.12 |
| live_all | 3164.06 | 2139.99 | 5325.75 | 0.00 | 5325.75 | 811 | 811 | 18.85 | 18.85 |
| median_all | 3647.02 | 2394.03 | 6041.04 | 13095.61 | 19136.65 | 821 | 821 | 19.00 | 19.00 |

Paired median savings for the candidate, with wins out of seven.

| Candidate | Control | First | Second | Pair |
|:--|:--|--:|--:|--:|
| live_switch | live_one | 0.71% (5) | 2.64% (6) | 1.30% (6) |
| live_switch | live_all | 2.82% (7) | -0.49% (2) | 1.55% (7) |
| live_switch | median_all | 15.33% (7) | 9.96% (7) | 13.20% (7) |
| live_all | median_all | 12.88% (7) | 10.45% (7) | 11.61% (7) |

First failed report of either kind and first failed call in ms.
Both include profile read. Scratch adds prior cost to first job.
All jobs preserved 18 failed calls and two setup errors.

| Arm | Any 1 | Any 2 | Call 1 | Call 2 | Scratch any | Scratch call |
|:--|--:|--:|--:|--:|--:|--:|
| live_switch | 1047.02 | 291.60 | 1047.02 | 291.60 | 1047.02 | 1047.02 |
| live_one | 1059.63 | 289.09 | 1059.63 | 289.09 | 1059.63 | 1059.63 |
| live_all | 1176.97 | 290.83 | 1176.97 | 290.83 | 1176.97 | 1176.97 |
| median_all | 1895.31 | 665.66 | 1900.85 | 674.35 | 14990.92 | 14996.45 |

Paired time saved to first failed call. Ranges span all seven blocks.

| Candidate | Control | First | Second |
|:--|:--|--:|--:|
| live_switch | live_one | 1.19% [-0.80%, 2.83%] (4) | -0.52% [-8.13%, 2.33%] (3) |
| live_switch | live_all | 10.28% [9.49%, 12.43%] (7) | -0.26% [-7.89%, 5.20%] (3) |
| live_switch | median_all | 44.64% [44.01%, 45.10%] (7) | 56.70% [53.66%, 58.20%] (7) |
| live_all | median_all | 38.23% [37.22%, 38.83%] (7) | 56.83% [54.32%, 58.10%] (7) |

Panel criterion met.

Worker plan and process sum across workers. Phase and residual
use the longest process. Preparation includes publication.

| Arm | Job | Prepare | Plan | Phase | Residual | Process | Read |
|:--|--:|--:|--:|--:|--:|--:|--:|
| live_switch | 1 | 8.361 | 2.862 | 772.647 | 2291.854 | 9148.320 | 0.000 |
| live_switch | 2 | 7.919 | 2.995 | 872.865 | 1249.255 | 6337.002 | 0.000 |
| live_one | 1 | 8.480 | 3.023 | 848.907 | 2183.938 | 9200.421 | 0.000 |
| live_one | 2 | 7.951 | 3.019 | 808.051 | 1362.405 | 6551.363 | 0.000 |
| live_all | 1 | 8.438 | 2.973 | 848.437 | 2333.725 | 9384.264 | 0.000 |
| live_all | 2 | 7.976 | 2.935 | 753.156 | 1367.187 | 6333.638 | 0.000 |
| median_all | 1 | 1.912 | 91.831 | 873.134 | 2712.368 | 10830.060 | 1.580 |
| median_all | 2 | 2.105 | 65.380 | 854.308 | 1499.420 | 7060.019 | 1.649 |
