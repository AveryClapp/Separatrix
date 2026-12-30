# D46 · NumPy 2.3.1 → 2.3.2 joint assignment

5554 target items including 6 skips or expected failures. 5554 exact matches.

Three source jobs took 14094.36 ms. Loading and reconstruction took 4.01 ms. Serial references took 7018.72 and 8315.22 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 16662 | 0.00 | 0.01 | 3.69 | 4249.48 | 963.98 | 5217.35 | 5217.35 | 5217.35 |
| bytes | 5554 | 0.26 | 0.67 | 5.60 | 4332.64 | 592.73 | 4933.34 | 4933.34 | 4933.34 |
| median | 16662 | 0.00 | 0.97 | 29.49 | 2494.62 | 1046.29 | 3555.87 | 3559.88 | 17654.24 |
| lpt | 5554 | 0.88 | 1.28 | 5.54 | 4058.30 | 500.49 | 4564.48 | 4568.49 | 18662.85 |
| protocol_beam | 6538 | 5.93 | 7.27 | 20.76 | 3241.30 | 594.64 | 3866.50 | 3870.51 | 17964.87 |
| selective | 5995 | 3.65 | 4.07 | 5.77 | 3164.64 | 488.30 | 3668.36 | 3672.37 | 17766.73 |
| robust | 5554 | 0.89 | 1.30 | 5.50 | 4065.30 | 498.77 | 4577.42 | 4581.43 | 18675.79 |
| anchor | 6436 | 1.26 | 2.63 | 20.10 | 2747.37 | 1022.36 | 3794.18 | 3798.20 | 17892.56 |
| joint_one | 6436 | 1.12 | 1.76 | 6.03 | 2843.66 | 521.19 | 3371.24 | 3375.25 | 8073.57 |
| joint_point | 6436 | 1.62 | 2.27 | 5.96 | 2896.18 | 573.24 | 3476.37 | 3480.38 | 17574.74 |
| joint | 6436 | 1.41 | 2.06 | 6.10 | 2811.51 | 599.73 | 3408.76 | 3412.77 | 17507.13 |

Paired warm ratios, ranges and wins for joint.

* cyclic / joint 1.522× [1.447, 1.565], 7/7 wins.
* bytes / joint 1.427× [1.370, 1.447], 7/7 wins.
* median / joint 1.031× [0.986, 1.099], 6/7 wins.
* lpt / joint 1.327× [1.277, 1.353], 7/7 wins.
* protocol_beam / joint 1.119× [1.082, 1.137], 7/7 wins.
* selective / joint 1.066× [1.026, 1.077], 7/7 wins.
* robust / joint 1.336× [1.301, 1.369], 7/7 wins.
* anchor / joint 1.105× [1.052, 1.120], 7/7 wins.
* joint_one / joint 0.981× [0.956, 0.995], 0/7 wins.
* joint_point / joint 0.994× [0.980, 1.022], 2/7 wins.

Joint_one charges 4698.32 ms of calibration from scratch.

Individual hybrid / candidate warm ratios with candidate wins.

* joint_one 1.045× [1.025, 1.123], 7/7 wins.
* joint_point 1.026× [1.007, 1.099], 7/7 wins.
* joint 1.031× [0.986, 1.099], 6/7 wins.

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 2999.07 | 3002.96 | 9770.67 |
| bytes | 3151.12 | 3270.37 | 8840.64 |
| median | 107.45 | 132.38 | 10417.00 |
| lpt | 2622.44 | 2477.84 | 8960.14 |
| protocol_beam | 1590.16 | 1185.41 | 9482.65 |
| selective | 1767.29 | 1358.35 | 9283.28 |
| robust | 2636.03 | 2484.14 | 8989.49 |
| anchor | 621.60 | 908.32 | 9606.85 |
| joint_one | 918.82 | 142.32 | 9830.11 |
| joint_point | 876.48 | 220.56 | 9929.73 |
| joint | 802.97 | 232.38 | 9821.07 |

Item counts in worker order and files assigned to multiple workers.

* anchor — 150, 1121, 4283 items. Shared files — linalg/tests/test_linalg.py.
* joint_one — 4913, 303, 338 items. Shared files — linalg/tests/test_linalg.py.
* joint_point — 4723, 573, 258 items. Shared files — linalg/tests/test_linalg.py.
* joint — 4660, 533, 361 items. Shared files — linalg/tests/test_linalg.py.
