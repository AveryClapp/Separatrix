# D41 · pandas index transfer

3140 target items including 12 skips or expected failures. 3140 exact matches.

Three source jobs took 5303.85 ms. Loading and reconstruction took 2.33 ms. Serial references took 2908.37 and 3482.13 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 9420 | 0.00 | 0.01 | 3.42 | 714.49 | 1498.43 | 2214.61 | 2214.61 | 2214.61 |
| bytes | 3140 | 0.50 | 0.80 | 4.95 | 1061.25 | 1091.52 | 2161.33 | 2161.33 | 2161.33 |
| median | 9420 | 0.00 | 0.70 | 19.14 | 666.14 | 1523.09 | 2195.80 | 2198.12 | 7501.98 |
| lpt | 3140 | 0.63 | 0.95 | 5.65 | 811.69 | 983.51 | 1800.53 | 1802.86 | 7106.71 |
| protocol_beam | 4499 | 17.55 | 18.56 | 15.20 | 721.92 | 1189.51 | 1944.94 | 1947.26 | 7251.12 |
| selective | 3165 | 3.49 | 3.80 | 5.10 | 810.44 | 987.04 | 1797.01 | 1799.33 | 7103.18 |
| robust | 3140 | 0.71 | 1.02 | 5.21 | 810.38 | 1005.76 | 1824.27 | 1826.60 | 7130.45 |
| first | 3140 | 0.47 | 0.78 | 4.72 | 782.15 | 1010.53 | 1799.28 | 1801.61 | 3575.44 |
| ellipsoid | 3140 | 0.48 | 0.80 | 5.11 | 602.65 | 1196.22 | 1802.85 | 1805.17 | 3579.00 |

Paired warm ratios, ranges and wins for ellipsoid.

* cyclic / ellipsoid 1.224× [1.217, 1.236], 7/7 wins.
* bytes / ellipsoid 1.192× [1.187, 1.209], 7/7 wins.
* median / ellipsoid 1.221× [1.208, 1.227], 7/7 wins.
* lpt / ellipsoid 1.001× [0.991, 1.010], 4/7 wins.
* protocol_beam / ellipsoid 1.070× [1.059, 1.085], 7/7 wins.
* selective / ellipsoid 0.996× [0.991, 1.011], 3/7 wins.
* robust / ellipsoid 1.005× [1.002, 1.015], 7/7 wins.
* first / ellipsoid 0.993× [0.984, 1.001], 1/7 wins.

First and ellipsoid each charge 1773.83 ms of calibration from scratch.

Secondary paired warm ratios, ranges and wins for robust.

* median / robust 1.208× [1.199, 1.221], 7/7 wins.
* lpt / robust 0.994× [0.979, 1.000], 1/7 wins.

Exploratory projections. First target job count beating each baseline assuming constant paired median savings and one shared profile load.

| Method | vs bytes | vs cyclic |
|:--|--:|--:|
| median | never | never |
| lpt | 15 | 14 |
| protocol_beam | 25 | 20 |
| selective | 15 | 14 |
| robust | 16 | 14 |
| first | 5 | 5 |
| ellipsoid | 6 | 5 |

The risk term changed worker IDs for 35 of 69 files.
