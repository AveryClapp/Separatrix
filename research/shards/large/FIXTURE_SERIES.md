# D117 · series

All 35 runs completed 2,848 cases with 3 failed calls and 0 setup errors. The fixture rule matched 3 of 20 files.

Medians in ms. Any includes setup errors. Call is the first failed call. Plan sums workers. Scratch charges 9831.54 ms calibration and 9.36 ms loading for hybrid (median) and hint.

| Method | Prepare | Plan | Any | Call | Wall | Scratch any | Scratch call | Scratch wall |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.64 | 61.04 | 1210.57 | 1210.57 | 1585.89 | 11051.46 | 11051.46 | 11426.79 |
| bytes_first | 0.40 | 5.87 | 815.73 | 815.73 | 1472.91 | 815.73 | 815.73 | 1472.91 |
| hint | 0.38 | 0.87 | 743.76 | 743.76 | 1430.64 | 10584.66 | 10584.66 | 11271.54 |
| literal | 0.82 | 0.85 | 861.43 | 861.43 | 1423.35 | 861.43 | 861.43 | 1423.35 |
| fixture | 5.36 | 0.85 | 744.55 | 744.55 | 1446.60 | 744.55 | 744.55 | 1446.60 |

Paired median time saved by fixture with wins out of seven.

| Baseline | Any | Call | Wall | Scratch call |
|:--|--:|--:|--:|--:|
| median | 38.70% (7) | 38.70% (7) | 9.27% (7) | 93.27% (7) |
| bytes_first | 7.92% (7) | 7.92% (7) | 1.03% (7) | 7.92% (7) |
| hint | -0.95% (2) | -0.95% (2) | -0.75% (1) | 92.97% (7) |
| literal | 13.46% (7) | 13.46% (7) | -1.00% (2) | 13.46% (7) |

Panel criterion met.
