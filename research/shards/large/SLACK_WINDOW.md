# D56 · pandas windows and resampling

10712 target items including 124 skips or expected failures. 10712 exact matches.

Three source jobs took 14860.89 ms. Loading and reconstruction took 8.47 ms. Serial references took 8416.40 and 8149.66 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 32136 | 0.00 | 0.01 | 4.78 | 2414.90 | 1436.02 | 3858.95 | 3858.95 | 3858.95 |
| bytes | 10712 | 0.24 | 1.09 | 6.43 | 3490.01 | 1195.61 | 4706.75 | 4706.75 | 4706.75 |
| median | 32136 | 0.00 | 1.84 | 58.77 | 2389.47 | 1428.63 | 3864.87 | 3873.33 | 18734.22 |
| lpt | 10712 | 1.73 | 2.58 | 6.39 | 2831.16 | 746.29 | 3589.34 | 3597.80 | 18458.69 |
| protocol_beam | 16994 | 6.08 | 9.00 | 45.81 | 2594.60 | 972.21 | 3626.54 | 3635.01 | 18495.90 |
| selective | 10712 | 6.90 | 7.92 | 6.42 | 2833.18 | 748.02 | 3601.96 | 3610.42 | 18471.31 |
| compressed | 10712 | 2.34 | 3.19 | 6.94 | 3220.77 | 1283.47 | 4523.56 | 4523.56 | 4523.56 |
| blend | 10712 | 2.71 | 3.56 | 6.41 | 3369.31 | 900.11 | 4293.63 | 4293.63 | 4293.63 |
| fifo | 32136 | 0.00 | 0.11 | 5.63 | 2483.72 | 1452.01 | 3951.37 | 3951.37 | 3951.37 |
| reserve_one | 15946 | 2.24 | 4.56 | 27.55 | 2382.11 | 1221.45 | 3609.78 | 3618.25 | 8577.62 |
| single | 15946 | 2.71 | 3.62 | 6.44 | 1934.73 | 1637.63 | 3605.92 | 3605.92 | 3605.92 |
| slack | 17722 | 2.73 | 3.64 | 7.87 | 2334.49 | 1266.27 | 3640.34 | 3640.34 | 3640.34 |

Paired warm ratios, ranges and wins for slack.

* cyclic / slack 1.060× [1.055, 1.073], 7/7 wins.
* bytes / slack 1.293× [1.282, 1.303], 7/7 wins.
* median / slack 1.059× [1.047, 1.074], 7/7 wins.
* lpt / slack 0.994× [0.980, 1.000], 0/7 wins.
* protocol_beam / slack 0.998× [0.990, 1.003], 3/7 wins.
* selective / slack 0.987× [0.976, 0.998], 0/7 wins.
* compressed / slack 1.244× [1.238, 1.275], 7/7 wins.
* blend / slack 1.180× [1.170, 1.187], 7/7 wins.
* fifo / slack 1.091× [1.080, 1.100], 7/7 wins.
* reserve_one / slack 0.992× [0.982, 1.015], 2/7 wins.
* single / slack 0.994× [0.979, 1.001], 1/7 wins.

Reserve_one charges 4959.37 ms of calibration from scratch. Single and slack require no prior timings.

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 26.21 | 29.92 | 11505.08 |
| bytes | 2201.56 | 2669.61 | 9676.17 |
| median | 42.94 | 10.34 | 11536.68 |
| lpt | 807.97 | 283.58 | 10226.55 |
| protocol_beam | 663.33 | 229.88 | 10558.64 |
| selective | 803.22 | 282.65 | 10240.59 |
| compressed | 1760.39 | 2353.82 | 9775.85 |
| blend | 2326.49 | 2481.24 | 9648.34 |
| fifo | 67.31 | 11.67 | 11788.50 |
| reserve_one | 233.96 | 45.68 | 10685.14 |
| single | 706.38 | 62.56 | 10668.43 |
| slack | 243.21 | 53.07 | 10776.15 |

Largest predicted private share across all workers and proxies. Measured share uses the median largest private worker phase sum divided by all phase time within each job. Claims sum worker lock times.

| Method | Shared files | Batches | Claims (ms) | Predicted | Measured |
|:--|:--|--:|--:|--:|--:|
| single | tests/resample/test_datetime_index.py | 328 | 3.92 | 30.66% | 24.89% |
| slack | tests/resample/test_datetime_index.py, tests/window/test_rolling.py | 439 | 4.62 | 25.13% | 21.13% |
| reserve_one | tests/resample/test_datetime_index.py | 341 | 3.54 | 43.90% | 21.26% |
