# D116 · datetime

All 42 runs completed 3,260 cases with 133 failed calls and 44 setup errors. The literal rule matched 12 of 26 files.

Medians in ms. Any includes setup errors. Call is the first failed call. Plan sums workers. Scratch charges 7102.84 ms calibration and 1.47 ms loading for hybrid (median) and hint.

| Method | Prepare | Plan | Any | Call | Wall | Scratch any | Scratch call | Scratch wall |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.70 | 20.20 | 1173.13 | 1256.39 | 2777.36 | 8277.44 | 8360.69 | 9881.66 |
| bytes | 0.51 | 6.40 | 810.58 | 810.58 | 2558.63 | 810.58 | 810.58 | 2558.63 |
| bytes_first | 0.51 | 6.03 | 812.68 | 812.68 | 2576.96 | 812.68 | 812.68 | 2576.96 |
| local | 0.34 | 1.09 | 747.58 | 747.58 | 2531.85 | 747.58 | 747.58 | 2531.85 |
| hint | 0.53 | 1.10 | 747.94 | 747.94 | 2528.51 | 7852.25 | 7852.25 | 9632.82 |
| literal | 0.91 | 1.10 | 745.27 | 745.27 | 2523.10 | 745.27 | 745.27 | 2523.10 |

Paired median time saved by literal with wins out of seven.

| Baseline | Any | Call | Wall | Scratch call |
|:--|--:|--:|--:|--:|
| median | 36.38% (7) | 40.61% (7) | 9.19% (7) | 91.10% (7) |
| bytes | 8.20% (7) | 8.20% (7) | 1.67% (7) | 8.20% (7) |
| bytes_first | 8.60% (7) | 8.60% (7) | 2.12% (7) | 8.60% (7) |
| local | 0.03% (4) | 0.03% (4) | -0.26% (3) | 0.03% (4) |
| hint | 0.24% (5) | 0.24% (5) | 0.05% (5) | 90.52% (7) |

Panel criterion missed.
