# D72 · worker overhead on arrays and windows

15853 items per comparison. All 56 timed comparisons preserved both suites. Loading took 99.20 ms. One prior job per suite cost 6190.15 ms and three each cost 18548.52 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.01 | 5.06 | 2916.97 | 2193.65 | 15228.65 | 5141.56 | 5141.56 | 5141.56 |
| median | 2.57 | 86.80 | 2946.69 | 2147.86 | 15322.62 | 5145.73 | 5244.92 | 23793.44 |
| lpt | 4.00 | 6.71 | 3324.48 | 1084.94 | 12837.19 | 4419.17 | 4518.36 | 23066.88 |
| lpt_one | 4.73 | 7.84 | 3341.39 | 1032.57 | 12813.91 | 4394.53 | 4493.73 | 10683.87 |
| delta | 18.69 | 15.35 | 2580.14 | 1830.76 | 13101.51 | 4470.27 | 4569.47 | 10759.62 |
| fixed50 | 5.22 | 7.23 | 3358.89 | 1071.54 | 13041.35 | 4450.63 | 4549.83 | 10739.97 |
| fitted | 4.70 | 8.16 | 3345.86 | 1049.00 | 12961.85 | 4412.83 | 4512.02 | 10702.17 |
| robust | 5.32 | 7.08 | 3339.79 | 1078.02 | 13037.10 | 4435.85 | 4535.05 | 10725.20 |

Paired warm ratios and wins for the second method.

* cyclic / robust 1.164× [0.958, 1.174], 6/7 wins.
* median / robust 1.172× [0.958, 1.192], 6/7 wins.
* lpt / robust 0.999× [0.825, 1.008], 3/7 wins.
* lpt_one / robust 0.997× [0.818, 1.029], 3/7 wins.
* delta / robust 1.012× [0.835, 1.112], 6/7 wins.
* fixed50 / robust 0.996× [0.826, 1.045], 3/7 wins.
* fitted / robust 0.991× [0.815, 1.005], 2/7 wins.

Fitted overhead was 16 µs per item. Changed files compare worker sets with lpt_one. Spread is median longest minus shortest process time.

| Method | Changed files | Spread (ms) |
|:--|--:|--:|
| lpt | 48 | 212.10 |
| lpt_one | 0 | 170.08 |
| delta | 52 | 82.40 |
| fixed50 | 8 | 134.02 |
| fitted | 49 | 141.15 |
| robust | 52 | 139.27 |
