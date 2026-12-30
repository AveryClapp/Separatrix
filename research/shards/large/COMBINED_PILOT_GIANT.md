# D84 · online replication on arithmetic and time

29934 items per comparison. All 56 timed comparisons preserved both suites. Loading took 201.82 ms. One prior job per suite cost 12140.38 ms and three each cost 36580.01 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| cyclic | 0.01 | 5.68 | 5205.59 | 3471.22 | 25427.95 | 8712.99 | 8712.99 | 8712.99 |
| median | 5.71 | 173.72 | 5203.96 | 3494.41 | 25741.09 | 8800.65 | 9002.47 | 45582.48 |
| lpt_one | 9.03 | 8.93 | 7547.89 | 1958.50 | 20149.48 | 9594.19 | 9796.01 | 21936.39 |
| adaptive | 11.21 | 11.42 | 4431.14 | 2908.06 | 21448.19 | 7393.86 | 7595.68 | 19736.06 |
| stream_bytes | 0.85 | 3.56 | 7612.30 | 1981.35 | 20491.37 | 9676.65 | 9676.65 | 9676.65 |
| stream_bytes_top | 0.85 | 3.96 | 5314.09 | 2298.39 | 22072.62 | 7692.27 | 7692.27 | 7692.27 |
| eager | 0.91 | 4.89 | 5379.33 | 2225.23 | 22274.67 | 7694.55 | 7694.55 | 7694.55 |
| pilot | 0.90 | 4.82 | 5426.56 | 2201.08 | 22036.91 | 7619.15 | 7619.15 | 7619.15 |

Paired warm ratios and wins for the second method.

* cyclic / pilot 1.132× [1.120, 1.145], 7/7 wins.
* median / pilot 1.145× [1.130, 1.172], 7/7 wins.
* lpt_one / pilot 1.246× [1.240, 1.279], 7/7 wins.
* adaptive / pilot 0.959× [0.955, 0.975], 0/7 wins.
* stream_bytes / pilot 1.266× [1.250, 1.296], 7/7 wins.
* stream_bytes_top / pilot 1.004× [0.992, 1.010], 5/7 wins.
* eager / pilot 1.010× [0.988, 1.016], 4/7 wins.

Median maximum helper wait includes reading the count and is charged in plan.

| Method | Pilot items | Total bytes | Replicate | Wait (ms) |
|:--|--:|--:|:--|--:|
| eager | 12871 | 1086834 | True | 0.22 |
| pilot | 12871 | 1086834 | True | 0.22 |

Collection times sum all file collections on the longest-running worker, included in residual.

| Method | File collections | Collection (ms) |
|:--|--:|--:|
| stream_bytes | 89 | 207.11 |
| stream_bytes_top | 91 | 862.87 |
| eager | 91 | 797.21 |
| pilot | 91 | 772.37 |

Fitted overhead was 30 µs per item. Counts include replicas. Spread is median longest minus shortest process time.

| Method | Maximum copies per file | Items collected | Spread (ms) |
|:--|--:|--:|--:|
| cyclic | 3 | 89802 | 512.72 |
| median | 3 | 89802 | 302.66 |
| lpt_one | 1 | 29934 | 4642.07 |
| adaptive | 2 | 42805 | 402.42 |
| stream_bytes | 1 | 29934 | 4263.75 |
| stream_bytes_top | 3 | 55676 | 468.32 |
| eager | 3 | 55676 | 448.10 |
| pilot | 3 | 55676 | 374.06 |
