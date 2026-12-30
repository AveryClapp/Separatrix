# D161 · index notifications

All 28 jobs matched 12,447 verdicts with 18 failed calls and 2 setup errors per job. Prior hybrid calibration and serialization took 13095.56 ms.

Medians in ms. Plan and process sum workers. Preparation includes
publication. Warm wall includes the profile read. Scratch adds the
prior hybrid cost. Hook is first failed call recorded in a worker.

| Arm | Read | Prepare | Plan | Process | Hook | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median | 1.87 | 2.07 | 67.77 | 9339.21 | 1429.65 | 3163.36 | 16258.92 |
| median_notify | 1.82 | 2.04 | 66.48 | 9301.33 | 1419.80 | 3145.62 | 16241.18 |
| fixture | 0.00 | 7.89 | 3.10 | 7954.15 | 734.97 | 2682.28 | 2682.28 |
| fixture_notify | 0.00 | 7.82 | 3.09 | 7965.84 | 733.18 | 2695.85 | 2695.85 |

Coordinator receipt in ms. Remaining is completion minus first
received failed call. Lag pools all delivered notices per arm.

| Arm | Call | Either | Remaining | Scratch call | Median lag | Max lag | Notices |
|:--|--:|--:|--:|--:|--:|--:|
| median_notify | 1419.845 | 1411.561 | 1726.260 | 14515.401 | 0.037 | 0.135 | 35 |
| fixture_notify | 733.254 | 733.254 | 1960.344 | 733.254 | 0.050 | 0.139 | 28 |

Fixture versus hybrid received call savings 48.31% with 7/7 wins. Paired range 47.82% to 49.17%.

With notification, fixture versus hybrid wall savings 14.42% with 7/7 wins. Paired range 10.65% to 15.87%.

median wall savings from enabling notification 0.73% with 5/7 wins.

fixture wall savings from enabling notification -0.55% with 3/7 wins.

Panel criterion met.
