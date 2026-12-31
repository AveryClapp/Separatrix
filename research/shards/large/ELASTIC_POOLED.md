# D162 · pooled stripe width

Seven scouts matched 34,501 source verdicts and 28 target jobs matched 34,671 verdicts.

Median source job including telemetry and catalog 9527.21 ms. Catalog 30.24 ms. Hybrid calibration and vector write 37434.02 ms.

Median ordinary inventory 756 files, 17.26 MiB. Every arm uses the directory cutoff and upstream reporting.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_stock | 288 | 12.94 | 157.00 | 5.64 | 10235.52 | 19762.73 | 57196.75 |
| single_stock | 288 | 12.94 | 159.91 | 0.07 | 8493.33 | 18205.93 | 18205.93 |
| release_stock | 288 | 12.94 | 140.75 | 0.07 | 8440.72 | 17967.93 | 17967.93 |
| elastic_stock | 288 | 12.94 | 140.05 | 0.07 | 8372.83 | 17905.12 | 17905.12 |

Leader widths in block order. Single and release use the same
width. Release and elastic immediately claim after the first file.

| Policy | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|:--|--:|--:|--:|--:|--:|--:|--:|
| Release | 3 | 3 | 3 | 3 | 3 | 3 | 3 |
| Elastic | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| Fixed setup (offline) | 2 | 2 | 2 | 2 | 2 | 2 | 2 |

Elastic changed width against release in 7/7 blocks. An exploratory replay with setup fixed at 50 µs per case changed the elastic decision in 0/7. No separate timing for that replay.

Live arms only. Medians in ms. Collection sums elapsed collection
time over workers. Copies counts collections beyond one per file.
Gap is the longest worker process minus the worker mean. These
quantities overlap with process time.

| Arm | Copies | Collection | Gap |
|:--|--:|--:|--:|
| single | 2 | 2907.80 | 19.30 |
| release | 2 | 2821.11 | 47.91 |
| elastic | 1 | 2693.59 | 69.36 |

Paired median savings and wins out of seven. Range gives the
smallest and largest individual target savings.

| Candidate | Control | Target | Range | Pair |
|:--|:--|--:|--:|--:|
| elastic_stock | median_stock | 18.21% (7) | 15.93% to 20.81% | 9.51% (7) |
| elastic_stock | single_stock | 2.69% (5) | -0.52% to 3.95% | 1.24% (5) |
| elastic_stock | release_stock | 1.16% (5) | -1.05% to 5.05% | 0.55% (5) |
| release_stock | single_stock | 0.10% (5) | -2.48% to 4.95% | 0.05% (5) |
| single_stock | median_stock | 16.66% (7) | 14.45% to 18.61% | 8.57% (7) |

Elastic criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_stock | 6.26 | 221.22 | 5692.71 | 4283.69 | 28465.51 |
| single_stock | 0.76 | 3.76 | 4896.35 | 3357.83 | 24784.35 |
| release_stock | 0.69 | 3.92 | 4896.10 | 3262.37 | 24550.29 |
| elastic_stock | 0.81 | 3.64 | 4210.93 | 4006.11 | 24360.19 |
