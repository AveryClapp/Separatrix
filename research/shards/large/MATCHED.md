# D24 · SciPy 1.15.2 to 1.16.0 with backend labels

Of 12654 target items, 148 matched exactly and 12408 matched after fallback.

Times are medians in milliseconds. Cold includes 21644.2 ms of prior calibration.

| Policy | Collection | Planning | Items | Residual | Longest process | Warm | Cold |
|:--|--:|--:|--:|--:|--:|--:|--:|
| hybrid | 1193.35 | 11.45 | 3123.26 | 1641.32 | 4771.35 | 6006.11 | 27650.28 |
| matched | 1203.18 | 16.06 | 2340.22 | 1831.74 | 4175.56 | 5393.17 | 27037.34 |
| scenario | 1194.38 | 20.41 | 2359.65 | 1822.57 | 4178.65 | 5393.08 | 27037.26 |

Paired warm wall ratios with observed ranges and wins for the denominator.

* hybrid / matched 1.109× [1.086, 1.127], 7/7 wins.
* hybrid / scenario 1.105× [1.082, 1.129], 7/7 wins.
* matched / scenario 0.999× [0.985, 1.017], 3/7 wins.
