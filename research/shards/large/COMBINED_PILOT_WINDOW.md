# D85 · online replication on conversions and windows

22078 items per comparison. All 56 timed comparisons preserved both suites. Loading took 143.58 ms. One prior job per suite cost 7076.90 ms and three each cost 21170.84 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.01 | 4.63 | 3270.52 | 3033.50 | 18863.92 | 6337.94 | 6337.94 | 6337.94 |
| median | 3.85 | 122.92 | 3366.94 | 2970.09 | 18797.79 | 6360.51 | 6504.09 | 27674.93 |
| lpt_one | 6.38 | 8.32 | 3792.99 | 1493.02 | 15586.50 | 5314.62 | 5458.21 | 12535.11 |
| adaptive | 6.69 | 8.12 | 3781.73 | 1561.47 | 15692.98 | 5372.50 | 5516.09 | 12592.99 |
| stream_bytes | 0.57 | 2.46 | 3173.02 | 2182.38 | 15796.05 | 5383.57 | 5383.57 | 5383.57 |
| stream_bytes_top | 0.58 | 2.58 | 3072.85 | 2379.05 | 15776.35 | 5411.15 | 5411.15 | 5411.15 |
| eager | 0.64 | 3.26 | 3200.37 | 2201.75 | 15751.56 | 5390.98 | 5390.98 | 5390.98 |
| pilot | 0.62 | 3.30 | 2551.49 | 2781.91 | 15705.03 | 5406.95 | 5406.95 | 5406.95 |

Paired warm ratios and wins for the second method.

* cyclic / pilot 1.180× [1.172, 1.190], 7/7 wins.
* median / pilot 1.185× [1.176, 1.195], 7/7 wins.
* lpt_one / pilot 0.992× [0.982, 1.002], 1/7 wins.
* adaptive / pilot 1.000× [0.988, 1.006], 3/7 wins.
* stream_bytes / pilot 0.998× [0.990, 1.016], 3/7 wins.
* stream_bytes_top / pilot 1.013× [0.990, 1.022], 6/7 wins.
* eager / pilot 1.002× [0.989, 1.015], 4/7 wins.

Median maximum helper wait includes reading the count and is charged in plan.

| Method | Pilot items | Total bytes | Replicate | Wait (ms) |
|:--|--:|--:|:--|--:|
| eager | 978 | 1055835 | False | 0.21 |
| pilot | 978 | 1055835 | False | 0.20 |

Collection times sum all file collections on the longest-running worker, included in residual.

| Method | File collections | Collection (ms) |
|:--|--:|--:|
| stream_bytes | 50 | 373.18 |
| stream_bytes_top | 52 | 392.74 |
| eager | 50 | 378.61 |
| pilot | 50 | 621.47 |

Fitted overhead was 29 µs per item. Counts include replicas. Spread is median longest minus shortest process time.

| Method | Maximum copies per file | Items collected | Spread (ms) |
|:--|--:|--:|--:|
| cyclic | 3 | 66234 | 73.08 |
| median | 3 | 66234 | 131.37 |
| lpt_one | 1 | 22078 | 163.41 |
| adaptive | 1 | 22078 | 181.91 |
| stream_bytes | 1 | 22078 | 257.14 |
| stream_bytes_top | 3 | 24034 | 284.25 |
| eager | 1 | 22078 | 257.62 |
| pilot | 1 | 22078 | 238.27 |
