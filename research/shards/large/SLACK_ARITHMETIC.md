# D58 · pandas arithmetic and scalars

23305 target items including 185 skips or expected failures. 23305 exact matches.

Three source jobs took 29110.79 ms. Loading and reconstruction took 18.00 ms. Serial references took 13527.70 and 13520.28 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 69915 | 0.00 | 0.01 | 5.45 | 4012.95 | 2575.60 | 6643.67 | 6643.67 | 6643.67 |
| bytes | 23305 | 0.38 | 2.36 | 8.57 | 7250.64 | 2433.13 | 9743.64 | 9743.64 | 9743.64 |
| median | 69915 | 0.00 | 4.73 | 136.59 | 3984.78 | 2548.78 | 6625.34 | 6643.34 | 35754.13 |
| lpt | 23305 | 3.86 | 5.90 | 9.64 | 7033.54 | 1882.30 | 8964.17 | 8982.17 | 38092.96 |
| protocol_beam | 53428 | 13.63 | 20.58 | 136.73 | 4101.74 | 1830.09 | 6028.55 | 6046.55 | 35157.34 |
| selective | 49178 | 16.70 | 18.86 | 14.59 | 4035.23 | 2041.28 | 6146.28 | 6164.28 | 35275.07 |
| compressed | 23305 | 3.63 | 5.59 | 10.60 | 7155.08 | 2290.51 | 9516.01 | 9516.01 | 9516.01 |
| blend | 23305 | 4.12 | 6.10 | 8.45 | 7075.96 | 2234.85 | 9361.26 | 9361.26 | 9361.26 |
| fifo | 69915 | 0.00 | 0.14 | 8.10 | 3952.94 | 2733.89 | 6743.64 | 6743.64 | 6743.64 |
| reserve_one | 49047 | 4.19 | 9.99 | 49.30 | 4477.95 | 2065.13 | 6623.33 | 6641.33 | 16314.05 |
| single | 49047 | 4.09 | 6.13 | 14.39 | 4272.13 | 2095.59 | 6425.22 | 6425.22 | 6425.22 |
| slack | 52513 | 4.10 | 6.15 | 15.82 | 4038.37 | 2311.44 | 6406.43 | 6406.43 | 6406.43 |
| priced | 58777 | 4.07 | 6.08 | 17.92 | 4282.91 | 2369.19 | 6717.54 | 6717.54 | 6717.54 |

Paired warm ratios, ranges and wins for priced.

* cyclic / priced 0.989× [0.978, 1.023], 2/7 wins.
* bytes / priced 1.459× [1.437, 1.472], 7/7 wins.
* median / priced 0.992× [0.944, 1.063], 2/7 wins.
* lpt / priced 1.343× [1.303, 1.415], 7/7 wins.
* protocol_beam / priced 0.897× [0.891, 1.185], 1/7 wins.
* selective / priced 0.909× [0.884, 0.925], 0/7 wins.
* compressed / priced 1.422× [1.348, 1.487], 7/7 wins.
* blend / priced 1.393× [1.337, 1.420], 7/7 wins.
* fifo / priced 1.012× [0.995, 1.065], 6/7 wins.
* reserve_one / priced 0.983× [0.948, 0.997], 0/7 wins.
* single / priced 0.954× [0.938, 1.307], 1/7 wins.
* slack / priced 0.960× [0.916, 0.973], 0/7 wins.

Reserve_one charges 9672.72 ms of calibration from scratch. Single and slack require no prior timings.

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 244.16 | 158.35 | 19600.19 |
| bytes | 6293.43 | 7823.31 | 13988.94 |
| median | 191.51 | 227.12 | 19424.06 |
| lpt | 5682.63 | 6324.42 | 14778.92 |
| protocol_beam | 363.62 | 229.23 | 17593.49 |
| selective | 187.25 | 399.16 | 17458.17 |
| compressed | 6317.35 | 7706.33 | 14131.10 |
| blend | 6105.89 | 7437.29 | 14265.80 |
| fifo | 83.36 | 25.88 | 20063.52 |
| reserve_one | 218.32 | 102.30 | 19573.70 |
| single | 133.82 | 37.49 | 19056.65 |
| slack | 254.65 | 58.79 | 18990.90 |
| priced | 251.68 | 89.36 | 19881.13 |

Largest predicted private share across all workers and proxies. Measured share uses the median largest private worker phase sum divided by all phase time within each job. Claims sum worker lock times.

| Method | Shared files | Batches | Claims (ms) | Predicted | Measured |
|:--|:--|--:|--:|--:|--:|
| single | tests/arithmetic/test_datetime64.py | 1609 | 14.74 | 32.27% | 8.70% |
| slack | tests/arithmetic/test_datetime64.py, tests/arithmetic/test_timedelta64.py | 1826 | 24.09 | 28.78% | 12.85% |
| priced | tests/arithmetic/test_datetime64.py, tests/arithmetic/test_timedelta64.py, tests/arithmetic/test_numeric.py | 2217 | 25.15 | 27.33% | 5.39% |
| reserve_one | tests/arithmetic/test_datetime64.py | 1612 | 15.29 | 37.89% | 7.77% |
