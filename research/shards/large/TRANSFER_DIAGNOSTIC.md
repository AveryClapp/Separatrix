# D130–132 · what changed before live claims?

For each original scout, reconstruct the single-model and robust
orders. Count changes among seven blocks. Initial ignores permutations
of workers. It compares the striped file, if any, and the unordered
set of three initial private files. Ordered also counts permutations
of those files across workers. Split counts changes in whether
to stripe at all. No single-model job is timed here.

Savings compare measured robust and hybrid jobs with the same full
cache. Show the paired median and observed range. Wall includes restore
and read. Sum and longest measure worker elapsed time, excluding
restore. Sum counts overlapping time and waiting. It does not measure
CPU consumption. Ranges describe these seven blocks on one machine.

| Panel | Order or split | Initial | Ordered | Split | Wall | Worker sum | Longest worker |
|:--|--:|--:|--:|--:|--:|--:|--:|
| graph | 7 | 0 | 0 | 0 | 25.09% [23.73%, 27.01%] | 27.03% [25.14%, 28.30%] | 32.23% [30.17%, 33.48%] |
| numerical | 4 | 0 | 0 | 0 | 15.67% [7.43%, 19.97%] | 15.20% [7.04%, 19.47%] | 17.93% [10.08%, 21.79%] |
| mixed | 7 | 0 | 0 | 0 | 21.39% [18.99%, 22.26%] | 16.02% [13.66%, 16.35%] | 22.58% [20.76%, 23.40%] |
