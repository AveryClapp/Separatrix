# D147 · mixed directory restore

Seven scouts matched 51,741 source verdicts and 35 target jobs matched 51,911 verdicts.

Median source job including telemetry and catalog 13447.78 ms. Catalog 33.31 ms. Hybrid calibration and vector write 44629.98 ms.

Median ordinary inventory 778 files, 17.39 MiB. Directory and compact matched full and bound admission respectively.

Medians in ms. Target includes restore and profile read. Pair adds
the required source job. Scratch also charges hybrid calibration.
MiB measures admitted logical bytes after invalidation.

| Arm | Files | MiB | Restore | Read | Target | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median_directory | 703 | 14.97 | 390.98 | 7.49 | 16235.51 | 29722.30 | 74352.28 |
| single_full | 703 | 14.97 | 445.10 | 0.09 | 12841.05 | 26383.41 | 26383.41 |
| single_directory | 703 | 14.97 | 433.38 | 0.09 | 12787.19 | 26316.49 | 26316.49 |
| single_bound | 290 | 13.04 | 193.19 | 0.10 | 12660.79 | 26258.08 | 26258.08 |
| single_compact | 290 | 13.04 | 162.59 | 0.09 | 12691.83 | 26126.11 | 26126.11 |

Replication only. [D144 stopped on a source failure](DIRECTORY.md).

Paired median savings and wins in seven blocks. A zero baseline has no ratio.

| Candidate | Control | Restore | Target | Pair |
|:--|:--|--:|--:|--:|
| single_directory | single_full | 7.56% (4) | 0.36% (4) | 0.18% (4) |
| single_compact | single_bound | 15.84% (6) | -0.64% (3) | -0.31% (3) |
| single_compact | single_directory | 59.54% (7) | 0.75% (5) | 0.36% (5) |
| single_directory | median_directory | -20.52% (2) | 21.28% (7) | 11.66% (7) |

single_directory criterion missed. single_compact criterion missed.

Target process detail in ms. Prepare includes publication.
Plan and process sum workers. Phase and residual use the longest worker.

| Arm | Prepare | Plan | Phase | Residual | Process |
|:--|--:|--:|--:|--:|--:|
| median_directory | 9.26 | 326.38 | 8254.40 | 7413.96 | 43279.67 |
| single_full | 1.25 | 6.51 | 6658.66 | 5856.54 | 36896.01 |
| single_directory | 1.30 | 6.90 | 6633.59 | 5764.02 | 36713.80 |
| single_bound | 1.35 | 6.77 | 6521.99 | 6113.66 | 36998.55 |
| single_compact | 1.21 | 6.73 | 6583.02 | 6588.05 | 36706.91 |
