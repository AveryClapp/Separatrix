# D54 · pandas dependency feedback with partial collection

2848 items per job. All 70 jobs reproduced the three expected failures. History loading and reconstruction took 8.67 ms. Calibration took 9831.54 ms.

Medians in ms. Preparation includes routing. Plan sums worker calls. Detection starts at job launch and ends at the first failed call report. Scratch adds loading and calibration for history methods.

| Method | Route | Prepare | Plan | Detection | Wall | Scratch detection | Scratch wall |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median | 0.00 | 0.63 | 60.40 | 1258.83 | 1614.23 | 11099.04 | 11454.44 |
| median_first | 0.00 | 0.63 | 60.77 | 1039.06 | 1628.19 | 10879.27 | 11468.40 |
| protocol_beam | 4.96 | 5.85 | 13.38 | 893.05 | 1468.85 | 10733.26 | 11309.06 |
| protocol_beam_first | 4.93 | 5.85 | 12.45 | 883.47 | 1467.42 | 10723.68 | 11307.63 |
| robust | 0.49 | 0.75 | 5.09 | 1164.54 | 1432.75 | 11004.75 | 11272.96 |
| robust_first | 0.50 | 0.76 | 5.49 | 867.01 | 1431.18 | 10707.22 | 11271.39 |
| bytes | 0.25 | 0.50 | 4.96 | 1017.77 | 1493.88 | 1017.77 | 1493.88 |
| bytes_first | 0.25 | 0.50 | 5.51 | 860.04 | 1496.07 | 860.04 | 1496.07 |
| reserve | 0.90 | 1.74 | 6.77 | 1034.39 | 1452.40 | 10874.60 | 11292.61 |
| reserve_first | 0.90 | 1.73 | 6.81 | 905.99 | 1448.18 | 10746.20 | 11288.39 |

Paired warm detection ratios, ranges and candidate wins.

* median / reserve_first 1.385× [1.367, 1.408], 7/7 wins.
* median_first / reserve_first 1.146× [1.138, 1.166], 7/7 wins.
* protocol_beam / reserve_first 0.985× [0.980, 1.003], 2/7 wins.
* protocol_beam_first / reserve_first 0.979× [0.967, 0.988], 0/7 wins.
* robust / reserve_first 1.285× [1.276, 1.296], 7/7 wins.
* robust_first / reserve_first 0.957× [0.943, 1.195], 1/7 wins.
* bytes / reserve_first 1.123× [1.110, 1.138], 7/7 wins.
* bytes_first / reserve_first 0.947× [0.934, 0.953], 0/7 wins.
* reserve / reserve_first 1.142× [1.129, 1.164], 7/7 wins.

Median summed claim times are included in wall.

* reserve — tests/series/methods/test_convert_dtypes.py, 98 batches, 0.92 ms of claims.
* reserve_first — tests/series/methods/test_convert_dtypes.py, 98 batches, 0.88 ms of claims.
