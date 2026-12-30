# D42 · time to first failure on pandas Series

2848 items per job. All 56 jobs reproduced the three expected failures. History loading and reconstruction took 9.41 ms. Calibration took 9831.54 ms.

Medians in ms. Preparation includes routing. Plan sums worker calls. Detection starts at job launch and ends at the first failed call report. Scratch adds loading and calibration for history methods.

| Method | Route | Prepare | Plan | Detection | Wall | Scratch detection | Scratch wall |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median | 0.00 | 0.62 | 58.63 | 1234.94 | 1598.86 | 11075.89 | 11439.81 |
| median_first | 0.00 | 0.62 | 60.35 | 1017.42 | 1597.65 | 10858.37 | 11438.59 |
| protocol_beam | 4.93 | 5.82 | 11.96 | 881.86 | 1446.39 | 10722.81 | 11287.34 |
| protocol_beam_first | 4.90 | 5.78 | 12.32 | 873.98 | 1440.70 | 10714.92 | 11281.65 |
| robust | 0.49 | 0.74 | 5.59 | 1147.94 | 1405.11 | 10988.88 | 11246.05 |
| robust_first | 0.49 | 0.75 | 5.41 | 854.89 | 1412.34 | 10695.84 | 11253.28 |
| bytes | 0.25 | 0.50 | 4.83 | 990.20 | 1474.63 | 990.20 | 1474.63 |
| bytes_first | 0.26 | 0.51 | 5.58 | 843.19 | 1470.36 | 843.19 | 1470.36 |

Paired warm detection ratios, ranges and candidate wins.

* median / bytes_first 1.463× [1.441, 1.468], 7/7 wins.
* median_first / bytes_first 1.202× [1.198, 1.214], 7/7 wins.
* protocol_beam / bytes_first 1.043× [1.033, 1.071], 7/7 wins.
* protocol_beam_first / bytes_first 1.035× [1.014, 1.381], 7/7 wins.
* robust / bytes_first 1.355× [1.342, 1.374], 7/7 wins.
* robust_first / bytes_first 1.011× [0.995, 1.136], 6/7 wins.
* bytes / bytes_first 1.179× [1.158, 1.182], 7/7 wins.
* median_first / robust_first 1.192× [1.058, 1.204], 7/7 wins.
* protocol_beam_first / robust_first 1.024× [0.895, 1.260], 6/7 wins.
