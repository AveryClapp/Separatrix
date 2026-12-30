# D95 · loading precomputed three-worker routes

Exploratory local microbenchmark with 21 write/read pairs per panel. All seven audited jobs per panel used the same profile-based route. Every timed read validated the file set and worker lists. Exact equality with the original route was checked outside timing.

| Panel | Bytes | Write (µs) | Read (µs) | Original plan (µs) | Modeled break-even jobs |
|:--|--:|--:|--:|--:|--:|
| D89 | 3107 | 47.67 | 66.54 | 7692.71 | 42 |
| D90 | 1599 | 40.21 | 53.79 | 2067.17 | never |
| D91 | 4654 | 47.79 | 61.04 | 10130.38 | 39 |
| D92 | 2738 | 44.21 | 59.79 | 2017.04 | 51 |
| D93 | 486 | 31.92 | 24.54 | 253.46 | 80 |

The model pays calibration, one history load, one median plan and one write. It replaces only route planning in each measured job with the median read, keeping every test, collection and verdict check. Break-even uses the median paired saving against scout. The job timings with cached routes are projections.

Assumes identical ordered manifests, worker count, profiles and planner settings. The file-set check alone cannot establish freshness. This experiment used a trusted local temporary file, warm filesystem caches and no remote transfer or durability guarantee. It does not enable caching in CI.
