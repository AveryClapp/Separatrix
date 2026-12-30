# D52 · SciPy partial queue

2221 target items including 17 skips or expected failures. 1868 exact matches.

Three source jobs took 21919.87 ms. Loading and reconstruction took 1.57 ms. Serial references took 10874.26 and 11577.09 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 6663 | 0.00 | 0.01 | 3.44 | 5450.77 | 1221.92 | 6663.59 | 6663.59 | 6663.59 |
| bytes | 2221 | 0.24 | 0.45 | 5.26 | 8304.99 | 912.63 | 9222.75 | 9222.75 | 9222.75 |
| median | 6663 | 0.00 | 0.47 | 16.77 | 4482.43 | 1217.85 | 5706.20 | 5707.77 | 27627.64 |
| lpt | 2221 | 0.39 | 0.60 | 5.73 | 4598.78 | 619.88 | 5232.94 | 5234.52 | 27154.39 |
| protocol_beam | 3391 | 4.52 | 5.22 | 13.81 | 4672.83 | 943.94 | 5645.79 | 5647.36 | 27567.24 |
| selective | 2221 | 1.59 | 1.80 | 5.01 | 4640.92 | 622.76 | 5264.44 | 5266.01 | 27185.89 |
| joint_one | 3137 | 0.76 | 1.21 | 5.48 | 4227.75 | 1206.67 | 5449.01 | 5450.58 | 12737.39 |
| novelty | 6663 | 0.00 | 0.44 | 7.07 | 4498.42 | 1291.12 | 5803.40 | 5804.97 | 13091.78 |
| fixed | 3137 | 0.73 | 0.94 | 5.51 | 4613.77 | 799.40 | 5411.36 | 5412.93 | 27332.80 |
| reserve_one | 3137 | 0.54 | 1.19 | 5.65 | 4051.26 | 1208.96 | 5292.61 | 5294.18 | 12580.99 |
| reserve | 3137 | 0.76 | 1.40 | 5.76 | 3988.58 | 1210.98 | 5207.93 | 5209.50 | 27129.37 |

Paired warm ratios, ranges and wins for reserve.

* cyclic / reserve 1.275× [1.259, 1.296], 7/7 wins.
* bytes / reserve 1.780× [1.728, 1.806], 7/7 wins.
* median / reserve 1.095× [1.056, 1.128], 7/7 wins.
* lpt / reserve 0.985× [0.968, 1.029], 3/7 wins.
* protocol_beam / reserve 1.077× [1.043, 1.108], 7/7 wins.
* selective / reserve 0.995× [0.970, 1.042], 3/7 wins.
* joint_one / reserve 1.044× [0.998, 1.067], 6/7 wins.
* novelty / reserve 1.101× [1.086, 1.151], 7/7 wins.
* fixed / reserve 1.037× [1.021, 1.060], 7/7 wins.
* reserve_one / reserve 0.992× [0.975, 1.035], 2/7 wins.

Joint_one, novelty and reserve_one each charge 7286.81 ms of calibration from scratch.

Paired warm ratios, ranges and candidate wins.

* median / reserve_one 1.099× [1.054, 1.145], 7/7 wins.
* novelty / reserve_one 1.118× [1.049, 1.158], 7/7 wins.
* median / reserve 1.095× [1.056, 1.128], 7/7 wins.
* novelty / reserve 1.101× [1.086, 1.151], 7/7 wins.

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 1565.46 | 1551.63 | 16950.82 |
| bytes | 7443.35 | 7414.38 | 14006.21 |
| median | 133.28 | 98.52 | 16921.72 |
| lpt | 642.27 | 175.02 | 15376.63 |
| protocol_beam | 558.72 | 563.78 | 16194.62 |
| selective | 633.61 | 164.78 | 15488.20 |
| joint_one | 140.46 | 463.54 | 15517.67 |
| novelty | 56.91 | 9.65 | 17376.70 |
| fixed | 904.30 | 794.73 | 15302.74 |
| reserve_one | 362.32 | 24.41 | 15812.52 |
| reserve | 361.66 | 32.06 | 15554.31 |

Median summed claim time is included in wall. The last two columns give median within-job ranges of worker phase sums before and after including the shared file.

| Policy | Shared file | Batches | Claims (ms) | Private spread (ms) | Final spread (ms) |
|:--|:--|--:|--:|--:|--:|
| fixed | spatial/tests/test_distance.py | 0 | 0.00 | 448.72 | 904.30 |
| reserve_one | spatial/tests/test_distance.py | 72 | 0.61 | 507.16 | 362.32 |
| reserve | spatial/tests/test_distance.py | 72 | 0.65 | 513.08 | 361.66 |
