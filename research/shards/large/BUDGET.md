# D109 · where live scheduling saves time

Exploratory accounting on D104–108. Each row compares a baseline
with robust on the same seven blocks. Positive values are mean ms
saved. Means keep the components additive up to rounding. Each job
uses three concurrent workers.

* Phases and other process time are averages across workers.
  Other includes collection, startup, worker planning and dispatch.
* Imbalance is the longest worker duration minus the average.
* Outside is wall minus the longest process. It includes preparation,
  launch skew and final checks.
* Wall excludes loading and prior jobs, as in the warm results.

These are elapsed durations. They do not measure CPU consumption
or identify causal effects. Even perfect redistribution at unchanged
total process time and outside cost could save only the imbalance.

| Panel | Baseline | Phases | Other | Imbalance | Outside | Wall |
|:--|:--|--:|--:|--:|--:|--:|
| index | median | 25.24 | 417.51 | -2.62 | 0.56 | 440.69 |
| index | scout | 3.99 | -22.62 | -0.07 | -5.01 | -23.72 |
| index | single | -14.66 | -4.66 | -3.95 | -1.37 | -24.64 |
| numerical | median | -63.39 | 353.02 | 91.21 | 1.71 | 382.56 |
| numerical | scout | 35.74 | -14.22 | 200.75 | 1.65 | 223.91 |
| numerical | single | -33.62 | 7.31 | -1.99 | 0.86 | -27.44 |
| pooled | median | 366.65 | 1151.52 | 462.30 | -14.69 | 1965.77 |
| pooled | scout | -25.51 | -172.82 | 187.04 | -18.91 | -30.20 |
| pooled | single | -2.76 | -15.46 | -1.42 | 7.51 | -12.13 |
| graph | median | 482.19 | 436.45 | 215.11 | 0.23 | 1133.97 |
| graph | scout | 2.89 | 3.38 | 8.08 | -1.16 | 13.19 |
| graph | single | -19.45 | -2.78 | 2.84 | -0.64 | -20.04 |
| mixed | median | 691.99 | 1830.31 | 1181.83 | -39.49 | 3664.64 |
| mixed | scout | 43.59 | 111.61 | 19.64 | -9.93 | 164.92 |
| mixed | single | 8.64 | 10.05 | -5.07 | -12.49 | 1.13 |

## Scope for further balancing

These fractions are scout imbalance divided by warm scout wall.
They bound the benefit from redistributing existing work alone,
holding summed durations and outside cost fixed. The final column
separately shows mean per-worker collection time saved by robust
against scout in ms, already included in Other above.

| Panel | Mean fraction | Largest fraction | Collection saved |
|:--|--:|--:|--:|
| index | 0.70% | 1.00% | -14.35 |
| numerical | 7.89% | 8.35% | -2.97 |
| pooled | 2.77% | 3.59% | -6.29 |
| graph | 0.86% | 3.14% | 9.50 |
| mixed | 0.71% | 0.94% | 39.24 |
