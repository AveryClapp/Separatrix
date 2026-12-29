## Warm wall time, ms

| Policy | humanize | click | attrs | packaging |
|:---|---:|---:|---:|---:|
| Collection | 125.68 | 147.89 | 211.07 | 241.01 |
| Random | 121.79 | 136.99 | 203.02 | 190.40 |
| Shortest first | 120.25 | 133.56 | 205.63 | 156.53 |
| Total lines | 128.28 | 133.56 | 203.35 | 179.60 |
| Additional lines | 118.78 | 136.12 | 207.64 | 216.19 |
| Changed functions | 125.82 | 141.30 | 206.86 | 181.88 |
| Sensitivity | 121.49 | 142.03 | 210.31 | 167.98 |

## First failing rank

| Policy | humanize | click | attrs | packaging |
|:---|---:|---:|---:|---:|
| Collection | 59 | 11 | 11 | 714 |
| Random | 11 | 3 | 2 | 293 |
| Shortest first | 2 | 3 | 10 | 3 |
| Total lines | 63 | 1 | 8 | 183 |
| Additional lines | 8 | 1 | 9 | 4 |
| Changed functions | 59 | 11 | 4 | 139 |
| Sensitivity | 2 | 11 | 4 | 21 |

## Test loop, ms

| Policy | humanize | click | attrs | packaging |
|:---|---:|---:|---:|---:|
| Collection | 11.96 | 9.31 | 11.86 | 98.33 |
| Random | 6.49 | 6.86 | 10.65 | 47.57 |
| Shortest first | 5.10 | 5.91 | 11.81 | 11.67 |
| Total lines | 12.44 | 5.40 | 11.25 | 33.72 |
| Additional lines | 5.87 | 5.50 | 11.50 | 11.92 |
| Changed functions | 12.03 | 8.18 | 10.86 | 28.17 |
| Sensitivity | 5.14 | 8.23 | 11.10 | 13.75 |

## Ordering, ms

| Policy | humanize | click | attrs | packaging |
|:---|---:|---:|---:|---:|
| Collection | 0.10 | 0.11 | 0.09 | 0.11 |
| Random | 0.11 | 0.11 | 0.10 | 0.18 |
| Shortest first | 0.14 | 0.14 | 0.12 | 0.27 |
| Total lines | 0.16 | 0.18 | 0.12 | 0.78 |
| Additional lines | 0.40 | 0.34 | 0.15 | 54.66 |
| Changed functions | 0.64 | 4.62 | 2.36 | 8.47 |
| Sensitivity | 0.69 | 4.74 | 2.41 | 9.04 |

## Cold cost, ms

| Policy | humanize | click | attrs | packaging |
|:---|---:|---:|---:|---:|
| Collection | 125.68 | 147.89 | 211.07 | 241.01 |
| Random | 121.79 | 136.99 | 203.02 | 190.40 |
| Shortest first | 305.57 | 320.82 | 442.01 | 447.83 |
| Total lines | 313.49 | 320.90 | 442.12 | 539.29 |
| Additional lines | 303.99 | 323.46 | 446.41 | 575.88 |
| Changed functions | 311.05 | 328.47 | 445.49 | 540.88 |
| Sensitivity | 308.50 | 330.78 | 449.25 | 550.86 |

## Sensitivity relative to each policy

Ratios below 1 favor sensitivity. Wins are strict comparisons of per-case warm medians.

| Comparator | Warm geometric mean | Warm wins | Worst warm ratio | Cold geometric mean |
|:---|---:|---:|---:|---:|
| Collection | 0.896 | 4/4 | 0.996 | 2.273 |
| Random | 0.986 | 2/4 | 1.037 | 2.502 |
| Shortest first | 1.042 | 0/4 | 1.073 | 1.068 |
| Total lines | 0.993 | 2/4 | 1.063 | 1.013 |
| Additional lines | 0.957 | 1/4 | 1.043 | 1.000 |
| Changed functions | 0.977 | 2/4 | 1.017 | 1.006 |
