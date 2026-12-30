# D45 · dominant-file split on NumPy

5554 target items including 6 skips or expected failures. 5552 exact matches.

Three source jobs took 16401.48 ms. Loading and reconstruction took 4.08 ms. Serial references took 7338.86 and 7343.81 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 16662 | 0.00 | 0.01 | 3.76 | 4249.31 | 963.83 | 5221.52 | 5221.52 | 5221.52 |
| bytes | 5554 | 0.27 | 0.68 | 5.65 | 4290.33 | 602.81 | 4920.23 | 4920.23 | 4920.23 |
| median | 16662 | 0.00 | 0.96 | 31.57 | 2595.01 | 935.85 | 3586.71 | 3590.78 | 19992.26 |
| lpt | 5554 | 0.87 | 1.28 | 5.46 | 4064.69 | 505.88 | 4575.91 | 4579.99 | 20981.47 |
| protocol_beam | 6256 | 6.02 | 7.37 | 20.05 | 3200.74 | 587.68 | 3812.30 | 3816.38 | 20217.86 |
| selective | 5995 | 3.62 | 4.02 | 5.58 | 3164.35 | 485.63 | 3656.47 | 3660.55 | 20062.03 |
| robust | 5554 | 0.89 | 1.29 | 5.35 | 4066.69 | 503.45 | 4576.39 | 4580.46 | 20981.94 |
| anchor_one | 6436 | 0.99 | 2.10 | 15.78 | 2769.25 | 1050.82 | 3840.55 | 3844.63 | 9309.14 |
| anchor | 6436 | 1.29 | 2.64 | 20.11 | 2788.87 | 1034.65 | 3844.82 | 3848.89 | 20250.38 |

Paired warm ratios, ranges and wins for anchor.

* cyclic / anchor 1.358× [1.324, 1.384], 7/7 wins.
* bytes / anchor 1.277× [1.252, 1.323], 7/7 wins.
* median / anchor 0.928× [0.911, 0.964], 0/7 wins.
* lpt / anchor 1.197× [1.164, 1.242], 7/7 wins.
* protocol_beam / anchor 0.989× [0.971, 1.011], 1/7 wins.
* selective / anchor 0.954× [0.932, 0.989], 0/7 wins.
* robust / anchor 1.192× [1.164, 1.206], 7/7 wins.
* anchor_one / anchor 0.994× [0.977, 1.030], 3/7 wins.

Anchor_one charges 5464.51 ms of calibration from scratch.

anchor_one replicated linalg/tests/test_linalg.py.

anchor replicated linalg/tests/test_linalg.py.

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 2991.28 | 2988.40 | 9802.95 |
| bytes | 3108.64 | 3223.11 | 8850.52 |
| median | 159.99 | 64.33 | 10640.63 |
| lpt | 2635.17 | 2486.64 | 8985.52 |
| protocol_beam | 1532.53 | 1106.45 | 9478.02 |
| selective | 1652.00 | 1568.96 | 9274.09 |
| robust | 2631.70 | 2473.18 | 8994.71 |
| anchor_one | 630.71 | 957.92 | 9644.39 |
| anchor | 670.10 | 960.52 | 9630.91 |
