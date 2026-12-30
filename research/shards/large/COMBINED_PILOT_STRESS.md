# D88 · threshold disagreement on arithmetic and conversions

34671 items per comparison. All 28 timed comparisons preserved both suites. Loading took 234.91 ms. One prior job per suite cost 11790.25 ms and three each cost 35420.74 ms.

Medians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.

| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| median | 6.70 | 202.22 | 6129.46 | 4216.54 | 29027.66 | 10462.91 | 10697.83 | 46118.57 |
| adaptive | 10.46 | 12.19 | 5308.35 | 2721.38 | 23462.93 | 8075.95 | 8310.86 | 20101.12 |
| eager | 0.78 | 4.35 | 7855.48 | 2153.13 | 22760.10 | 10049.95 | 10049.95 | 10049.95 |
| pilot | 0.80 | 4.43 | 7853.56 | 2157.91 | 22751.41 | 10046.97 | 10046.97 | 10046.97 |

Paired warm ratios and wins for the second method.

* median / pilot 1.041× [1.027, 1.076], 7/7 wins.
* adaptive / pilot 0.805× [0.797, 0.814], 0/7 wins.
* eager / pilot 1.003× [0.992, 1.014], 4/7 wins.
* median / eager 1.036× [1.026, 1.067], 7/7 wins.
* adaptive / eager 0.803× [0.792, 0.808], 0/7 wins.
* pilot / eager 0.997× [0.986, 1.008], 3/7 wins.

Median maximum helper wait includes reading the count and is charged in plan.

| Method | Pilot items | Total bytes | Replicate | Wait (ms) |
|:--|--:|--:|:--|--:|
| eager | 978 | 1268515 | False | 0.23 |
| pilot | 978 | 1268515 | False | 0.23 |

Collection times sum all file collections on the longest-running worker, included in residual.

| Method | File collections | Collection (ms) |
|:--|--:|--:|
| eager | 70 | 211.33 |
| pilot | 70 | 213.03 |

Fitted overhead was 37 µs per item. Counts include replicas. Spread is median longest minus shortest process time.

| Method | Maximum copies per file | Items collected | Spread (ms) |
|:--|--:|--:|--:|
| median | 3 | 104013 | 1136.03 |
| adaptive | 2 | 47542 | 433.25 |
| eager | 1 | 34671 | 3670.37 |
| pilot | 1 | 34671 | 3702.90 |
