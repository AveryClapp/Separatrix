# D157 · worker history replay

Seven jobs per row. Prior cases count executions on the focal
worker before the Index variant. Times are medians in ms. Plan
covers reconstructing the fixed placement. Collection sums three
workers. Process is the longest worker. Wall includes preparation
and checking observed execution order. Drift counts all cases with
any phase disagreement across the seven jobs.

| Release | Order | Cases per job | Prior cases | Plan | Collection | Process | Wall | Drift |
|:--|:--|--:|--:|--:|--:|--:|--:|--:|
| 2.3.2 | front | 51,741 | 444 | 8.48 | 5064.17 | 13221.40 | 13351.80 | 0 |
| 2.3.2 | original | 51,741 | 16,574 | 8.67 | 4901.09 | 13207.36 | 13286.47 | 0 |
| 2.3.3 | front | 51,911 | 444 | 8.48 | 4876.55 | 13242.88 | 13350.74 | 0 |
| 2.3.3 | original | 51,911 | 12,727 | 8.34 | 4910.56 | 13072.40 | 13201.93 | 0 |

Reliability gate passed for the observed jobs.
