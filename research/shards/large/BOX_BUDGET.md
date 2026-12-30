# D135–138 · scope for reducing imbalance

Extend [D109](BUDGET.md) to the matched full-cache experiments.
Each row subtracts the candidate from single, so positive means
savings. Values are means in ms and add up to rounding. Before
includes profile read and restore. Phases and other process
time are worker averages. Gap is longest minus average process
duration. Outside includes preparation, launch skew and final
checks. Elapsed time includes waiting. This is an accounting
identity and does not identify the cause of changes.

| Panel | Candidate | Before | Phases | Other | Gap | Outside | Total |
|:--|:--|--:|--:|--:|--:|--:|--:|
| mixed | box | -62.40 | -311.92 | -252.91 | 2.19 | -9.10 | -634.15 |
| mixed | live | -100.72 | -74.29 | -60.05 | 3.41 | -10.67 | -242.33 |
| mixed | median | -40.56 | -642.04 | -1702.60 | -1255.39 | 20.53 | -3620.07 |
| graph | box | -36.58 | 3.78 | -17.27 | 2.70 | 1.24 | -46.14 |
| graph | live | 1.74 | 10.62 | 8.60 | -1.88 | 0.15 | 19.23 |
| graph | median | -18.04 | -302.45 | -430.59 | -215.04 | -1.09 | -967.21 |
| numerical | box | 16.37 | -71.81 | -30.11 | -192.12 | -0.04 | -277.70 |
| numerical | live | 1.77 | -15.32 | 21.92 | 1.50 | -1.05 | 8.82 |
| numerical | median | 15.21 | -25.95 | -431.42 | -92.24 | -0.97 | -535.37 |
| pooled | box | 37.27 | 11.83 | -9.18 | 4.70 | -21.99 | 22.63 |
| pooled | live | 8.12 | -12.33 | 36.48 | -2.67 | -8.88 | 20.73 |
| pooled | median | 51.04 | -251.99 | -1058.93 | -491.74 | -3.22 | -1754.84 |

If only worker imbalance changed, even perfect equalization could
save at most the following fractions of single-model target time
including restore. This holds summed worker time and all outside
costs fixed. It allows arbitrary redistribution without overhead.

| Panel | Median | Maximum | Blocks with at least 2% |
|:--|--:|--:|--:|
| mixed | 0.45% | 1.04% | 0 |
| graph | 0.58% | 0.71% | 0 |
| numerical | 0.66% | 1.03% | 0 |
| pooled | 0.42% | 0.52% | 0 |
