# D94 · modeled profile reuse against scout

Each workload uses its measured profile cost and paired warm wall savings in ms. A positive saving favors the profiled scheduler. Reuse counts are the first integer number of identical jobs at which its cumulative wall is lower.

| Panel | Warm method | Calibration | Load | Saving | Load once | Reload each time | Range with reload |
|:--|:--|--:|--:|--:|--:|--:|:--|
| D89 | adaptive | 11790.25 | 224.89 | 279.40 | 44 | 217 | 28 to never |
| D90 | adaptive | 4066.15 | 33.57 | -10.80 | never | never | 50 to never |
| D91 | adaptive | 10903.50 | 195.15 | 282.37 | 40 | 126 | 34 to never |
| D92 | lpt | 6540.75 | 9.83 | 128.75 | 51 | 56 | 49 to 69 |
| D93 | lpt | 8906.38 | 1.25 | 111.52 | 80 | 81 | 26 to 1071 |

The model pays calibration once, then either loads history once or reloads it on every job. The range substitutes the best and worst observed paired savings for the median. It measures sensitivity to the observed timings. No refresh, invalidation or change in workload is modeled. Profiles already available at no acquisition cost would change these thresholds.

D89–91 use one source job per suite and load the combined study archives, including validation rows. D92–93 use three source jobs and load only source history. Archive loading overstates what a compact production profile would require. Warm timings already include scheduling, worker startup, collection and validation.
