# D25R · SciPy FFT worker placement

3227 target items with 0 skipped or expected failures. Timing matches totaled 29 before and 29 after backend fallback.

Source calibration 8006.5 ms. Serial verification reference 2599.2 ms.

Medians in milliseconds. Planning sums all planner calls. Items and residual refer to the longest worker. Inline planning overlaps across workers.

| Method | Separate collection | Publish | Planning | Items | Residual | Warm | Cold |
|:--|--:|--:|--:|--:|--:|--:|--:|
| standalone | 508.55 | 0.00 | 3.75 | 944.95 | 636.19 | 2095.60 | 10102.13 |
| hybrid | 0.00 | 0.88 | 15.12 | 953.71 | 640.61 | 1605.53 | 9612.06 |
| matched | 0.00 | 0.88 | 18.21 | 949.89 | 637.57 | 1598.21 | 9604.74 |
| scenario | 0.00 | 0.86 | 21.84 | 956.07 | 641.78 | 1607.83 | 9614.36 |

Paired warm wall ratios with observed ranges and wins for the denominator.

* standalone / matched 1.313× [1.305, 1.324], 7/7 wins.
* hybrid / matched 1.000× [0.994, 1.009], 4/7 wins.
* matched / scenario 0.995× [0.985, 1.007], 2/7 wins.
