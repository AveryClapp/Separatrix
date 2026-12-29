# D11 · cold builds, four workers

Ratios above one favor longest predicted duration first. Ranges span seven paired blocks.

| Project | Lexical / longest | Ninja / longest | Longest beats lexical | Longest beats Ninja |
|:--|--:|--:|--:|--:|
| zlib | 1.107 [0.984, 1.157] | 1.109 [1.011, 1.136] | 6/7 | 7/7 |
| lz4 | 0.991 [0.936, 1.005] | 1.004 [0.948, 1.037] | 3/7 | 4/7 |
| lua | 1.136 [0.941, 1.166] | 1.184 [1.050, 1.586] | 6/7 | 7/7 |

## Median stage times in milliseconds

Compile span is the interval from first object start to last object completion.
Lower bound uses measured durations and assumes each task keeps its cost under rescheduling.

| Project | Method | Wall | Build | Compile span | Lower bound | Link | Run |
|:--|:--|--:|--:|--:|--:|--:|--:|
| zlib | ninja | 309.97 | 259.34 | 234.00 | 203.25 | 22.00 | 49.98 |
| zlib | lexical | 310.10 | 252.60 | 230.46 | 199.96 | 21.33 | 51.63 |
| zlib | longest | 280.36 | 230.23 | 208.18 | 200.30 | 21.46 | 49.64 |
| lz4 | ninja | 640.78 | 586.71 | 561.00 | 561.00 | 22.00 | 51.89 |
| lz4 | lexical | 624.72 | 570.77 | 549.33 | 546.60 | 21.54 | 52.71 |
| lz4 | longest | 639.41 | 585.34 | 563.44 | 563.44 | 21.41 | 54.07 |
| lua | ninja | 628.00 | 572.26 | 546.00 | 462.50 | 24.00 | 55.74 |
| lua | lexical | 606.43 | 549.44 | 526.87 | 439.35 | 22.17 | 55.14 |
| lua | longest | 526.96 | 474.12 | 451.02 | 444.11 | 22.39 | 52.84 |
