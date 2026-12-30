# D36 · NumPy lib transfer

4050 target items including 160 skips or expected failures. 4018 exact matches.

Three source jobs took 3668.37 ms. Loading and reconstruction took 2.79 ms. Serial references took 3277.79 and 3099.04 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 12150 | 0.00 | 0.01 | 5.55 | 706.32 | 707.37 | 1421.10 | 1421.10 | 1421.10 |
| bytes | 4050 | 0.23 | 0.55 | 6.98 | 685.94 | 531.40 | 1229.06 | 1229.06 | 1229.06 |
| median | 12150 | 0.00 | 0.76 | 24.02 | 636.39 | 701.46 | 1353.90 | 1356.69 | 5025.07 |
| lpt | 4050 | 0.62 | 0.94 | 7.65 | 669.45 | 450.31 | 1130.54 | 1133.33 | 4801.70 |
| protocol_beam | 5377 | 4.29 | 5.36 | 17.78 | 572.11 | 545.86 | 1133.97 | 1136.76 | 4805.14 |
| selective | 4050 | 2.59 | 2.92 | 5.27 | 671.75 | 453.94 | 1134.67 | 1137.46 | 4805.84 |

Paired warm ratios, ranges and wins for selective replication.

* cyclic / selective 1.255× [1.213, 1.285], 7/7 wins.
* bytes / selective 1.078× [1.056, 1.088], 7/7 wins.
* median / selective 1.187× [1.176, 1.203], 7/7 wins.
* lpt / selective 0.999× [0.964, 1.012], 2/7 wins.
* protocol_beam / selective 1.001× [0.970, 1.011], 4/7 wins.
