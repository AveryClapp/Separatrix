# D63 · pandas groupby

18579 target items including 79 skips or expected failures. 18579 exact matches.

Three source jobs took 23500.79 ms. Loading and reconstruction took 15.04 ms. Serial references took 17257.31 and 17127.47 ms.

Medians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker.

| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 55737 | 0.00 | 0.01 | 4.17 | 4660.96 | 3230.13 | 7905.51 | 7905.51 | 7905.51 |
| bytes | 18579 | 0.30 | 1.75 | 7.52 | 5659.53 | 2192.46 | 7922.89 | 7922.89 | 7922.89 |
| median | 55737 | 0.00 | 3.18 | 102.01 | 4560.03 | 3189.03 | 7756.69 | 7771.73 | 31272.52 |
| lpt | 18579 | 2.81 | 4.41 | 7.64 | 4516.32 | 2529.19 | 7111.98 | 7127.02 | 30627.81 |
| protocol_beam | 18865 | 9.03 | 13.70 | 56.56 | 4549.00 | 2514.37 | 7124.43 | 7139.47 | 30640.26 |
| selective | 18628 | 11.62 | 13.07 | 8.39 | 4588.95 | 2480.09 | 7095.67 | 7110.71 | 30611.50 |
| reserve_one | 22083 | 4.05 | 8.12 | 20.43 | 5182.54 | 1953.47 | 7197.80 | 7212.84 | 14950.28 |
| lpt_one | 18579 | 3.87 | 5.35 | 7.85 | 5144.59 | 2225.72 | 7402.12 | 7417.16 | 15154.61 |
| phase | 22083 | 3.96 | 8.12 | 21.71 | 5254.69 | 1987.00 | 7405.24 | 7420.28 | 15157.73 |
| nominal | 18581 | 3.99 | 8.21 | 18.12 | 4953.75 | 2265.31 | 7244.08 | 7259.13 | 14996.57 |
| interval | 20105 | 4.03 | 8.35 | 20.06 | 4457.68 | 2705.54 | 7195.00 | 7210.04 | 14947.49 |

Paired warm ratios, ranges and wins for interval.

* cyclic / interval 1.101× [1.040, 1.203], 7/7 wins.
* bytes / interval 1.099× [1.002, 1.127], 7/7 wins.
* median / interval 1.070× [1.037, 1.098], 7/7 wins.
* lpt / interval 0.978× [0.891, 1.020], 2/7 wins.
* protocol_beam / interval 0.989× [0.914, 1.085], 2/7 wins.
* selective / interval 0.982× [0.950, 1.016], 2/7 wins.
* reserve_one / interval 1.000× [0.916, 1.035], 4/7 wins.
* lpt_one / interval 1.039× [0.944, 1.207], 5/7 wins.
* phase / interval 1.010× [0.911, 1.145], 4/7 wins.
* nominal / interval 0.984× [0.962, 1.110], 3/7 wins.

One source job cost 7737.45 ms. The last five methods use only that job for placement and charge full history loading on first use.

Prior elapsed times summed across workers in ms. Medians over three jobs. Outside phases is protocol minus setup, call and teardown.

| Prior outcome | Items | Phases | Protocol | Outside phases |
|:--|--:|--:|--:|--:|
| Skip or expected failure | 79 | 51.98 | 3757.56 | 3705.57 |
| Other | 18500 | 12445.93 | 14346.11 | 1900.18 |

Median worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.

| Method | Phase spread | Process spread | Process sum |
|:--|--:|--:|--:|
| cyclic | 164.59 | 157.90 | 23436.22 |
| bytes | 4872.23 | 2709.86 | 19998.11 |
| median | 134.29 | 83.88 | 23067.64 |
| lpt | 3266.90 | 311.93 | 20764.78 |
| protocol_beam | 3335.59 | 344.96 | 20808.61 |
| selective | 3297.88 | 288.22 | 20803.62 |
| reserve_one | 1954.79 | 233.35 | 21076.96 |
| lpt_one | 3817.17 | 227.91 | 21808.88 |
| phase | 3673.56 | 161.13 | 21730.75 |
| nominal | 3807.22 | 254.04 | 21328.12 |
| interval | 2063.11 | 232.57 | 21126.85 |

Shared files and median summed claim time. Changed routes count files assigned to different worker sets than nominal.

| Method | Shared file | Claims (ms) | Changed routes |
|:--|:--|--:|--:|
| reserve_one | tests/groupby/methods/test_value_counts.py | 4.12 | 17 |
| lpt_one | none | 0.00 | 3 |
| phase | tests/groupby/methods/test_value_counts.py | 6.29 | 17 |
| nominal | tests/groupby/methods/test_corrwith.py | 0.06 | 0 |
| interval | tests/groupby/transform/test_transform.py | 1.93 | 17 |
