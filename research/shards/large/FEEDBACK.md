# D33 · pandas 2.3.2 with python-dateutil 4.0.0

2848 items per job. All 28 jobs reproduced all three expected failures. Source profiles cost 9831.5 ms.

Median milliseconds. Detection measures the first failed call report inside pytest. Cold includes calibration. All jobs ran through completion.

| Method | Prepare | Plan sum | First failure | Wall | Cold failure | Cold wall |
|:--|--:|--:|--:|--:|--:|--:|
| median | 0.63 | 60.78 | 1211.31 | 1570.41 | 11042.85 | 11401.95 |
| median_first | 0.62 | 59.74 | 1003.50 | 1570.03 | 10835.03 | 11401.57 |
| protocol_beam | 5.78 | 11.42 | 864.39 | 1412.46 | 10695.93 | 11243.99 |
| protocol_beam_first | 5.83 | 12.35 | 849.18 | 1417.59 | 10680.72 | 11249.13 |

Paired original / dependency-first warm ratios, ranges and dependency-first wins.

* median detection 1.211× [1.175, 1.221], 7/7 wins.
* median wall 1.000× [0.990, 1.010], 4/7 wins.
* protocol_beam detection 1.013× [0.202, 1.023], 5/7 wins.
* protocol_beam wall 1.002× [0.291, 1.015], 4/7 wins.
