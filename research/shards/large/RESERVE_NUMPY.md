# D53 · NumPy partial queue

5583 target items including 6 skips or expected failures. 5553 exact matches.

Three source jobs took 14932.79 ms. Loading and reconstruction took 4.21 ms. Serial references took 7425.33 and 8174.16 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 16749 | 0.00 | 0.01 | 3.91 | 3124.18 | 974.65 | 4096.05 | 4096.05 | 4096.05 |
| bytes | 5583 | 0.26 | 0.67 | 5.75 | 4321.78 | 648.94 | 4975.72 | 4975.72 | 4975.72 |
| median | 16749 | 0.00 | 0.96 | 31.92 | 2790.90 | 917.34 | 3716.97 | 3721.18 | 18653.98 |
| lpt | 5583 | 0.82 | 1.23 | 5.57 | 3989.80 | 516.99 | 4508.37 | 4512.58 | 19445.37 |
| protocol_beam | 6552 | 6.23 | 7.68 | 20.87 | 3166.84 | 623.72 | 3804.76 | 3808.97 | 18741.76 |
| selective | 6053 | 3.69 | 4.14 | 5.64 | 2807.69 | 1061.76 | 3884.08 | 3888.29 | 18821.09 |
| joint_one | 6523 | 1.12 | 1.77 | 6.33 | 2851.15 | 591.86 | 3442.83 | 3447.04 | 8527.49 |
| novelty | 16749 | 0.00 | 0.80 | 12.69 | 2732.06 | 1099.65 | 3876.66 | 3880.87 | 8961.32 |
| fixed | 6523 | 1.76 | 2.17 | 5.62 | 3098.75 | 701.84 | 3807.08 | 3811.29 | 18744.08 |
| reserve_one | 6523 | 1.24 | 2.42 | 9.16 | 2294.68 | 1107.65 | 3452.38 | 3456.60 | 8537.04 |
| reserve | 6523 | 1.78 | 2.93 | 9.98 | 2277.14 | 1108.63 | 3433.84 | 3438.06 | 18370.85 |

Paired warm ratios, ranges and wins for reserve.

* cyclic / reserve 1.208× [1.163, 1.278], 7/7 wins.
* bytes / reserve 1.452× [1.404, 1.534], 7/7 wins.
* median / reserve 1.067× [1.026, 1.123], 7/7 wins.
* lpt / reserve 1.320× [1.281, 1.375], 7/7 wins.
* protocol_beam / reserve 1.105× [1.088, 1.142], 7/7 wins.
* selective / reserve 1.132× [1.096, 1.184], 7/7 wins.
* joint_one / reserve 1.003× [0.973, 1.044], 4/7 wins.
* novelty / reserve 1.132× [1.096, 1.177], 7/7 wins.
* fixed / reserve 1.095× [1.049, 1.168], 7/7 wins.
* reserve_one / reserve 1.003× [0.960, 1.036], 4/7 wins.

Joint_one, novelty and reserve_one each charge 5080.45 ms of calibration from scratch.

Paired warm ratios, ranges and candidate wins.

* median / reserve_one 1.083× [1.023, 1.149], 7/7 wins.
* novelty / reserve_one 1.123× [1.092, 1.188], 7/7 wins.
* median / reserve 1.067× [1.026, 1.123], 7/7 wins.
* novelty / reserve 1.132× [1.096, 1.177], 7/7 wins.

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 1473.08 | 1513.18 | 10295.03 |
| bytes | 3143.70 | 3317.35 | 8955.18 |
| median | 238.01 | 129.33 | 10929.74 |
| lpt | 2526.99 | 2371.35 | 8995.09 |
| protocol_beam | 1465.42 | 988.93 | 9687.53 |
| selective | 1271.56 | 1704.09 | 9392.44 |
| joint_one | 597.74 | 186.79 | 10097.42 |
| novelty | 83.64 | 8.91 | 11598.91 |
| fixed | 995.43 | 1180.64 | 9915.00 |
| reserve_one | 530.20 | 77.70 | 10186.92 |
| reserve | 540.42 | 78.80 | 10131.28 |

Median summed claim time is included in wall. The last two columns give median within-job ranges of worker phase sums before and after including the shared file.

| Policy | Shared file | Batches | Claims (ms) | Private spread (ms) | Final spread (ms) |
|:--|:--|--:|--:|--:|--:|
| fixed | linalg/tests/test_linalg.py | 0 | 0.00 | 943.16 | 995.43 |
| reserve_one | linalg/tests/test_linalg.py | 99 | 0.85 | 848.56 | 530.20 |
| reserve | linalg/tests/test_linalg.py | 99 | 0.85 | 859.22 | 540.42 |
