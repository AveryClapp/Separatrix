# D82 · file dispatch on pandas dateutil failures

2848 items per job. All 56 jobs reproduced the three expected failures. History loading and reconstruction took 9.33 ms. Calibration took 9831.54 ms.

Medians in ms. Preparation includes routing. Plan sums worker calls. Detection starts at job launch and ends at the first failed call report. Scratch adds loading and calibration for history methods.

| Method | Route | Prepare | Plan | Detection | Wall | Scratch detection | Scratch wall |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median | 0.00 | 0.64 | 61.12 | 1264.65 | 1632.81 | 11105.52 | 11473.68 |
| median_first | 0.00 | 0.65 | 62.43 | 1048.84 | 1635.56 | 10889.70 | 11476.43 |
| bytes | 0.25 | 0.50 | 4.88 | 1013.41 | 1495.41 | 1013.41 | 1495.41 |
| bytes_first | 0.26 | 0.51 | 5.56 | 863.30 | 1502.60 | 863.30 | 1502.60 |
| prefix_first | 4.48 | 4.76 | 5.30 | 859.31 | 1420.79 | 10700.17 | 11261.66 |
| dispatch | 0.30 | 0.36 | 0.60 | 916.81 | 1469.27 | 916.81 | 1469.27 |
| local | 0.29 | 0.36 | 0.85 | 914.26 | 1470.92 | 914.26 | 1470.92 |
| hint | 0.39 | 0.46 | 0.84 | 793.52 | 1474.67 | 10634.39 | 11315.54 |

Paired warm detection ratios, ranges and candidate wins.

* median / hint 1.595× [1.572, 1.617], 7/7 wins.
* median_first / hint 1.325× [1.304, 1.332], 7/7 wins.
* bytes / hint 1.277× [1.269, 1.290], 7/7 wins.
* bytes_first / hint 1.085× [1.075, 1.218], 7/7 wins.
* prefix_first / hint 1.086× [1.066, 1.094], 7/7 wins.
* dispatch / hint 1.153× [1.145, 1.169], 7/7 wins.
* local / hint 1.155× [1.135, 1.167], 7/7 wins.

Paired median hint / bytes_first full wall was 0.986×.
