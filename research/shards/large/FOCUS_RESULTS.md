# D60 · dependency-aware collection

2848 items per job. All 77 jobs reproduced the three expected failures. History loading and reconstruction took 9.54 ms. Calibration took 9831.54 ms.

Medians in ms. Preparation includes routing. Plan sums worker calls. Detection starts at job launch and ends at the first failed call report. Scratch adds loading and calibration for history methods.

| Method | Route | Prepare | Plan | Detection | Wall | Scratch detection | Scratch wall |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median | 0.00 | 0.65 | 65.21 | 1312.37 | 1696.97 | 11153.45 | 11538.05 |
| median_first | 0.00 | 0.64 | 62.74 | 1082.49 | 1716.10 | 10923.57 | 11557.18 |
| protocol_beam | 5.04 | 5.97 | 13.97 | 928.81 | 1539.42 | 10769.89 | 11380.50 |
| protocol_beam_first | 5.11 | 6.11 | 14.14 | 923.02 | 1525.84 | 10764.10 | 11366.92 |
| robust | 0.50 | 0.76 | 5.46 | 1210.91 | 1489.10 | 11051.99 | 11330.18 |
| robust_first | 0.50 | 0.76 | 5.88 | 905.52 | 1490.59 | 10746.60 | 11331.67 |
| bytes | 0.26 | 0.51 | 5.53 | 1064.17 | 1567.70 | 1064.17 | 1567.70 |
| bytes_first | 0.26 | 0.51 | 5.82 | 900.95 | 1568.81 | 900.95 | 1568.81 |
| expanded_first | 22.33 | 22.59 | 5.84 | 941.34 | 1616.93 | 941.34 | 1616.93 |
| focus | 0.69 | 0.94 | 5.37 | 1003.51 | 1842.45 | 1003.51 | 1842.45 |
| focus_first | 0.70 | 0.96 | 5.62 | 927.07 | 1821.98 | 927.07 | 1821.98 |

Paired warm detection ratios, ranges and candidate wins.

* median / focus_first 1.425× [1.409, 1.478], 7/7 wins.
* median_first / focus_first 1.176× [1.158, 1.200], 7/7 wins.
* protocol_beam / focus_first 1.003× [0.993, 1.061], 5/7 wins.
* protocol_beam_first / focus_first 1.000× [0.977, 1.009], 4/7 wins.
* robust / focus_first 1.311× [1.299, 1.331], 7/7 wins.
* robust_first / focus_first 0.975× [0.971, 0.991], 0/7 wins.
* bytes / focus_first 1.149× [1.129, 1.162], 7/7 wins.
* bytes_first / focus_first 0.972× [0.964, 1.229], 2/7 wins.
* expanded_first / focus_first 1.018× [1.002, 1.044], 7/7 wins.
* focus / focus_first 1.086× [1.072, 1.148], 7/7 wins.

Source matches include tests/series/methods/test_fillna.py.
Median paired focus_first / bytes_first completion ratio was 1.165×.

Items collected per worker in index order.

* bytes_first — 1129, 1283, 436.
* expanded_first — 1099, 1273, 476.
* focus_first — 225, 2012, 611.

First failed call by worker and file, with ties resolved by worker index.

* bytes_first — worker 2, tests/series/methods/test_describe.py, 7/7 blocks.
* expanded_first — worker 2, tests/series/methods/test_describe.py, 7/7 blocks.
* focus — worker 0, tests/series/methods/test_fillna.py, 7/7 blocks.
* focus_first — worker 2, tests/series/methods/test_describe.py, 7/7 blocks.
