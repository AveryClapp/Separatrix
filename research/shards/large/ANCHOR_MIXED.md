# D158 · mixed reservation

Seven scouts matched 51,741 source verdicts and 28 target jobs matched 51,911 verdicts.

Median source job including telemetry and catalog 13761.35 ms. Catalog 33.97 ms. Hybrid calibration and vector write 44629.94 ms.

Median ordinary inventory 778 files, 17.39 MiB. All arms use the directory cutoff and upstream reporting.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_stock | 290 | 13.04 | 162.62 | 7.79 | 16044.14 | 29858.76 | 74488.69 |
| single_stock | 290 | 13.04 | 164.43 | 0.09 | 12494.01 | 26369.89 | 26369.89 |
| front_stock | 290 | 13.04 | 163.63 | 0.11 | 12472.19 | 26147.81 | 26147.81 |
| anchor_stock | 290 | 13.04 | 163.79 | 0.11 | 12683.94 | 26234.28 | 26234.28 |

Anchor striped the leader in 4/7 blocks and differed from front before live claims in 4/7. Exploratory count of anchor target wins over front on changed plans was 0.

Number of cases before each focal test on its worker. Across
seven blocks, show medians and the maximum prior case count.
Prior files is the maximum distinct other files seen before either
case. Hybrid can put the two cases on separate workers.

| Arm | Index | Series | Maximum | Prior files |
|:--|--:|--:|--:|--:|
| median_stock | 16,643 | 16,644 | 16,644 | 138 |
| single_stock | 12,799 | 12,800 | 14,457 | 12 |
| front_stock | 444 | 445 | 445 | 0 |
| anchor_stock | 444 | 445 | 445 | 0 |

Paired median savings and wins out of seven.

| Candidate | Control | Target | Pair |
|:--|:--|--:|--:|
| anchor_stock | median_stock | 21.10% (7) | 11.38% (7) |
| anchor_stock | single_stock | -1.74% (2) | -0.83% (2) |
| anchor_stock | front_stock | -0.88% (2) | -0.42% (2) |
| front_stock | single_stock | 1.76% (4) | 0.84% (4) |
| single_stock | median_stock | 22.44% (7) | 12.11% (7) |

Anchor criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_stock | 9.44 | 320.77 | 8347.79 | 7510.05 | 43343.79 |
| single_stock | 1.23 | 6.35 | 6253.74 | 6651.96 | 36489.35 |
| front_stock | 1.31 | 6.18 | 5343.01 | 6998.96 | 36280.12 |
| anchor_stock | 1.37 | 6.67 | 6872.82 | 6799.19 | 37073.19 |
