# D22 · timing scenarios versus individual hybrid

Darwin arm64, Python 3.12.16. Times are medians in milliseconds.

Item and residual times refer to the longest process. Residual includes imports, collection, dispatch and shutdown.

## numpy 2.2.5

15493 collected, 6 skipped or expected failures. Three serial profiles cost 26225.2 ms.

| Policy | Planning | Items | Residual | Longest process | Wall | Cold wall |
|:--|--:|--:|--:|--:|--:|--:|
| hybrid | 12.09 | 2615.64 | 1461.38 | 4077.02 | 4106.97 | 30332.16 |
| scenario | 16.93 | 2745.16 | 1484.40 | 4235.96 | 4270.71 | 30495.90 |

Median paired hybrid / scenario 1.001× [0.902, 1.095]. Scenario won 4/7 pairs.

## scipy 1.15.2

12706 collected, 6 skipped or expected failures. Three serial profiles cost 29134.7 ms.

| Policy | Planning | Items | Residual | Longest process | Wall | Cold wall |
|:--|--:|--:|--:|--:|--:|--:|
| hybrid | 9.33 | 2201.66 | 1731.93 | 3902.39 | 3926.34 | 33061.04 |
| scenario | 13.66 | 2091.75 | 1718.58 | 3800.91 | 3822.45 | 32957.15 |

Median paired hybrid / scenario 1.029× [0.878, 1.056]. Scenario won 6/7 pairs.
