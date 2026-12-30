# D159 · series notifications

All 28 jobs matched 2,848 verdicts with 3 failed calls and 0 setup errors per job. Prior hybrid calibration and serialization took 9832.19 ms.

Medians in ms. Plan and process sum workers. Preparation includes
publication. Warm wall includes the profile read. Scratch adds the
prior hybrid cost. Hook is first failed call recorded in a worker.

| Arm | Read | Prepare | Plan | Process | Hook | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|
| median | 0.51 | 0.64 | 59.29 | 4853.37 | 1243.36 | 1634.06 | 11466.25 |
| median_notify | 0.52 | 0.65 | 19.75 | 4801.14 | 1241.98 | 1616.31 | 11448.50 |
| fixture | 0.00 | 5.50 | 0.92 | 4344.01 | 754.48 | 1467.33 | 1467.33 |
| fixture_notify | 0.00 | 5.61 | 0.91 | 4339.16 | 752.83 | 1463.29 | 1463.29 |

Coordinator receipt in ms. Remaining is completion minus first
received failed call. Lag pools all delivered notices per arm.

| Arm | Call | Either | Remaining | Scratch call | Median lag | Max lag | Notices |
|:--|--:|--:|--:|--:|--:|--:|
| median_notify | 1242.054 | 1242.054 | 388.714 | 11074.240 | 0.071 | 0.136 | 14 |
| fixture_notify | 752.899 | 752.899 | 716.402 | 752.899 | 0.070 | 0.103 | 14 |

Fixture versus hybrid received call savings 39.07% with 7/7 wins. Paired range 38.30% to 43.78%.

With notification, fixture versus hybrid wall savings 9.32% with 7/7 wins. Paired range 8.49% to 16.95%.

median wall savings from enabling notification 0.35% with 4/7 wins.

fixture wall savings from enabling notification -0.70% with 2/7 wins.

Panel criterion met.
