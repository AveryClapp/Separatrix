# D23 · cross-release transfer

Medians in milliseconds. Cold includes three serial source profiles. Both policies pay for target collection. The independent serial oracle is for validation only.

## numpy 2.2.5 → 2.3.1

15522 target IDs, 31 new, 2 removed, 7 skipped or expected failures.

Calibration 25222.5 ms. Serial target oracle 9523.6 ms.

| Method | Collect | Plan | Items | Residual | Longest worker | Warm | Cold |
|:--|--:|--:|--:|--:|--:|--:|--:|
| hybrid | 736.45 | 15.34 | 2634.69 | 1335.96 | 3970.66 | 4733.49 | 29955.94 |
| protocol | 734.31 | 20.68 | 2652.33 | 1341.66 | 3991.79 | 4749.91 | 29972.36 |

Hybrid process imbalance (longest minus mean, median over pairs) 110.31 ms.

Median paired hybrid / protocol 0.997× [0.985, 1.017]. Protocol won 2/7 pairs.

## scipy 1.15.2 → 1.16.0

12654 target IDs, 12506 new, 12558 removed, 6 skipped or expected failures.

Calibration 21644.2 ms. Serial target oracle 14073.4 ms.

| Method | Collect | Plan | Items | Residual | Longest worker | Warm | Cold |
|:--|--:|--:|--:|--:|--:|--:|--:|
| hybrid | 1200.07 | 11.49 | 3065.65 | 1611.95 | 4681.57 | 5900.05 | 27544.23 |
| protocol | 1199.85 | 15.31 | 3205.94 | 1694.21 | 4909.91 | 6144.74 | 27788.91 |

Hybrid process imbalance (longest minus mean, median over pairs) 706.37 ms.

Median paired hybrid / protocol 0.958× [0.953, 0.977]. Protocol won 0/7 pairs.
