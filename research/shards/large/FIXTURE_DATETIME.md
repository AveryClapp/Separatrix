# D118 · datetime

All 35 runs completed 3,260 cases with 133 failed calls and 44 setup errors. The fixture rule matched 16 of 26 files.

Medians in ms. Any includes setup errors. Call is the first failed call. Plan sums workers. Scratch charges 7102.84 ms calibration and 1.63 ms loading for hybrid (median) and hint.

| Method | Prepare | Plan | Any | Call | Wall | Scratch any | Scratch call | Scratch wall |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 0.71 | 21.76 | 1205.12 | 1290.79 | 2854.06 | 8309.58 | 8395.26 | 9958.53 |
| bytes_first | 0.51 | 6.51 | 828.57 | 831.66 | 2630.68 | 828.57 | 831.66 | 2630.68 |
| hint | 0.53 | 1.13 | 766.47 | 766.47 | 2586.23 | 7870.94 | 7870.94 | 9690.69 |
| literal | 0.90 | 1.11 | 762.11 | 762.11 | 2578.85 | 762.11 | 762.11 | 2578.85 |
| fixture | 4.63 | 1.12 | 767.92 | 767.92 | 2589.61 | 767.92 | 767.92 | 2589.61 |

Paired median time saved by fixture with wins out of seven.

| Baseline | Any | Call | Wall | Scratch call |
|:--|--:|--:|--:|--:|
| median | 36.37% (7) | 40.78% (7) | 8.99% (7) | 90.85% (7) |
| bytes_first | 7.33% (7) | 7.66% (7) | 1.85% (7) | 7.66% (7) |
| hint | -0.41% (1) | -0.41% (1) | -0.26% (3) | 90.24% (7) |
| literal | -0.75% (0) | -0.75% (0) | -0.12% (2) | -0.75% (0) |

Panel criterion missed.
