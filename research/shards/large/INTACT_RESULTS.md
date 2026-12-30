# D35 · whole-file scheduling on pandas DataFrame methods

Rebuilding timing history from the D34 archive took 12.06 ms. Source jobs took 7949.86 ms combined.

Medians in ms. Preparation includes routing. Worker planning sums concurrent calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| bytes | 3269 | 0.31 | 0.61 | 4.99 | 830.84 | 1816.21 | 2652.07 | 2652.07 | 2652.07 |
| point | 4444 | 6.66 | 7.71 | 14.12 | 443.57 | 1991.38 | 2450.41 | 2462.47 | 10412.32 |
| lpt | 3269 | 0.59 | 0.90 | 4.89 | 444.90 | 1922.01 | 2372.29 | 2384.35 | 10334.20 |
| intact | 3269 | 3.18 | 3.48 | 4.95 | 461.11 | 1913.78 | 2381.06 | 2393.12 | 10342.97 |

Paired warm ratios, ranges and wins for the denominator.

* bytes / intact 1.115× [1.099, 1.170], 7/7 wins.
* point / intact 1.032× [1.022, 1.041], 7/7 wins.
* lpt / intact 0.996× [0.991, 1.006], 2/7 wins.
* point / lpt 1.036× [1.019, 1.043], 7/7 wins.
* bytes / lpt 1.118× [1.097, 1.178], 7/7 wins.
