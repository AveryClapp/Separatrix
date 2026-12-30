# D74 · prior dependency match placement

2848 items per job. All 70 jobs reproduced the three expected failures. History loading and reconstruction took 9.35 ms. Calibration took 9831.54 ms.

Medians in ms. Preparation includes routing. Plan sums worker calls. Detection starts at job launch and ends at the first failed call report. Scratch adds loading and calibration for history methods.

| Method | Route | Prepare | Plan | Detection | Wall | Scratch detection | Scratch wall |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median | 0.00 | 0.61 | 60.86 | 1293.22 | 1667.75 | 11134.11 | 11508.63 |
| median_first | 0.00 | 0.62 | 60.50 | 1058.31 | 1655.75 | 10899.20 | 11496.64 |
| protocol_beam | 5.05 | 6.01 | 12.86 | 915.89 | 1503.55 | 10756.77 | 11344.43 |
| protocol_beam_first | 5.05 | 6.01 | 13.55 | 901.54 | 1494.72 | 10742.43 | 11335.61 |
| robust | 0.50 | 0.75 | 5.75 | 1199.05 | 1464.70 | 11039.94 | 11305.59 |
| robust_first | 0.49 | 0.75 | 5.53 | 884.81 | 1455.46 | 10725.69 | 11296.34 |
| bytes | 0.26 | 0.50 | 5.55 | 1037.88 | 1532.32 | 1037.88 | 1532.32 |
| bytes_first | 0.27 | 0.52 | 5.71 | 884.12 | 1535.17 | 884.12 | 1535.17 |
| prefix | 4.74 | 5.04 | 5.93 | 1017.84 | 1449.17 | 10858.72 | 11290.06 |
| prefix_first | 4.63 | 4.90 | 6.13 | 873.69 | 1443.35 | 10714.57 | 11284.24 |

Paired warm detection ratios, ranges and candidate wins.

* median / prefix_first 1.470× [1.448, 1.489], 7/7 wins.
* median_first / prefix_first 1.208× [1.198, 1.235], 7/7 wins.
* protocol_beam / prefix_first 1.047× [1.033, 1.053], 7/7 wins.
* protocol_beam_first / prefix_first 1.032× [1.011, 1.046], 7/7 wins.
* robust / prefix_first 1.369× [1.340, 1.373], 7/7 wins.
* robust_first / prefix_first 1.009× [0.995, 1.020], 6/7 wins.
* bytes / prefix_first 1.187× [1.180, 1.192], 7/7 wins.
* bytes_first / prefix_first 1.010× [0.992, 1.311], 5/7 wins.
* prefix / prefix_first 1.159× [1.150, 1.180], 7/7 wins.

Predicted maxima in ms, excluding common startup.

| Method | Through matches | All tests | Worker item counts |
|:--|--:|--:|:--|
| robust_first | 53.92 | 457.72 | 1009, 1056, 783 |
| prefix_first | 37.01 | 473.12 | 1055, 1092, 701 |

Paired median prefix_first / robust_first full wall was 0.999×.
