# D160 · datetime notifications

All 28 jobs matched 3,260 verdicts with 133 failed calls and 44 setup errors per job. Prior hybrid calibration and serialization took 7103.60 ms.

Medians in ms. Plan and process sum workers. Preparation includes
publication. Warm wall includes the profile read. Scratch adds the
prior hybrid cost. Hook is first failed call recorded in a worker.

| Arm | Read | Prepare | Plan | Process | Hook | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median | 0.59 | 0.71 | 21.45 | 8011.43 | 1280.12 | 2836.66 | 9940.26 |
| median_notify | 0.58 | 0.70 | 20.79 | 8020.13 | 1279.68 | 2825.22 | 9928.81 |
| fixture | 0.00 | 4.61 | 1.17 | 7121.60 | 754.65 | 2572.25 | 2572.25 |
| fixture_notify | 0.00 | 4.60 | 1.17 | 7137.59 | 758.96 | 2566.43 | 2566.43 |

Coordinator receipt in ms. Remaining is completion minus first
received failed call. Lag pools all delivered notices per arm.

| Arm | Call | Either | Remaining | Scratch call | Median lag | Max lag | Notices |
|:--|--:|--:|--:|--:|--:|--:|
| median_notify | 1279.720 | 1191.823 | 1546.757 | 8383.315 | 0.036 | 0.143 | 42 |
| fixture_notify | 759.062 | 759.062 | 1810.615 | 759.062 | 0.047 | 0.123 | 34 |

Fixture versus hybrid received call savings 40.77% with 7/7 wins. Paired range 39.99% to 41.57%.

With notification, fixture versus hybrid wall savings 9.12% with 7/7 wins. Paired range 8.73% to 12.83%.

median wall savings from enabling notification -0.09% with 3/7 wins.

fixture wall savings from enabling notification -0.14% with 3/7 wins.

Panel criterion met.
