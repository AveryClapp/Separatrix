# D114 · series

All 42 runs completed 2,848 cases with 3 failed calls and 0 setup errors. The literal rule matched 1 of 20 files.

Medians in ms. Any includes setup errors. Call is the first failed call. Plan sums workers. Scratch charges 9831.54 ms calibration and 9.07 ms loading for hybrid (median) and hint.

| Method | Prepare | Plan | Any | Call | Wall | Scratch any | Scratch call | Scratch wall |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.63 | 59.48 | 1175.87 | 1175.87 | 1547.46 | 11016.48 | 11016.48 | 11388.07 |
| bytes | 0.40 | 5.39 | 937.21 | 937.21 | 1424.99 | 937.21 | 937.21 | 1424.99 |
| bytes_first | 0.40 | 5.30 | 785.59 | 785.59 | 1429.65 | 785.59 | 785.59 | 1429.65 |
| local | 0.32 | 0.81 | 834.24 | 834.24 | 1381.82 | 834.24 | 834.24 | 1381.82 |
| hint | 0.40 | 0.83 | 716.49 | 716.49 | 1387.92 | 10557.10 | 10557.10 | 11228.53 |
| literal | 0.82 | 0.83 | 843.48 | 843.48 | 1388.01 | 843.48 | 843.48 | 1388.01 |

Paired median time saved by literal with wins out of seven.

| Baseline | Any | Call | Wall | Scratch call |
|:--|--:|--:|--:|--:|
| median | 28.36% (7) | 28.36% (7) | 9.78% (7) | 92.34% (7) |
| bytes | 10.67% (7) | 10.67% (7) | 1.75% (7) | 10.67% (7) |
| bytes_first | -7.37% (0) | -7.37% (0) | 2.08% (7) | -7.37% (0) |
| local | -0.65% (1) | -0.65% (1) | -0.31% (3) | -0.65% (1) |
| hint | -17.86% (0) | -17.86% (0) | -0.01% (2) | 92.02% (7) |

Panel criterion missed.
