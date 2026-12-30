# D120 · index

All 35 runs completed 12,447 cases with 18 failed calls and 2 setup errors. The fixture rule matched 4 of 61 files.

Medians in ms. Any includes setup errors. Call is the first failed call. Plan sums workers. Scratch charges 13093.45 ms calibration and 6.01 ms loading for hybrid (median) and hint.

| Method | Prepare | Plan | Any | Call | Wall | Scratch any | Scratch call | Scratch wall |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 2.06 | 66.26 | 1415.87 | 1416.37 | 3142.03 | 14515.33 | 14515.83 | 16241.49 |
| bytes_first | 1.44 | 8.06 | 913.20 | 940.10 | 2816.38 | 913.20 | 940.10 | 2816.38 |
| hint | 1.07 | 3.00 | 734.89 | 734.89 | 2687.06 | 13834.35 | 13834.35 | 15786.52 |
| literal | 1.94 | 2.99 | 793.92 | 793.92 | 2696.84 | 793.92 | 793.92 | 2696.84 |
| fixture | 7.89 | 2.95 | 735.12 | 735.12 | 2684.87 | 735.12 | 735.12 | 2684.87 |

Paired median time saved by fixture with wins out of seven.

| Baseline | Any | Call | Wall | Scratch call |
|:--|--:|--:|--:|--:|
| median | 48.14% (7) | 48.24% (7) | 14.95% (7) | 94.95% (7) |
| bytes_first | 19.21% (7) | 20.87% (7) | 4.45% (6) | 20.87% (7) |
| hint | -0.68% (1) | -0.68% (1) | -0.29% (3) | 94.69% (7) |
| literal | 7.33% (6) | 7.33% (6) | 0.39% (5) | 7.33% (6) |

Panel criterion met.
