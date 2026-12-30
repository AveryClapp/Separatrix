# D40 · shared process setup across releases

Freeze before timing scikit-learn 1.7.2 → 1.8.0. Combine D39 then D38
in their specified file orders. These are familiar suites on a new
target release. Retain D39's environments except for wheel versions,
three workers, independent serial references, three historical byte
jobs, all verdict checks and stage accounting. No failure is designated.

D39 suggests the first parallel mutual information test starts a process
pool that RFE can reuse. The 1.7.2 byte route puts both files together.
Use that observed combined cost directly. Treat the two files as a
single unit on the target. Schedule units by descending worst historical
total including 50 µs collection per item. Place each on the worker
minimizing its resulting maximum load across the three historical
scenarios, breaking ties by total then worker number.

Run the six D36 methods then robust (same algorithm without grouping),
apart (move only mutual information from the grouped plan to the
lightest other worker by worst predicted load), pool (grouped). Shuffle
each of seven blocks from this order with seed 2065. The apart intervention
keeps the RFE worker and all its other files fixed. Compare RFE item time,
RFE worker process time, total worker time and wall. Check whether any
local savings survive the change in balance. This tests placement and
does not directly observe pool creation. The affinity is manually
specified from D39, so the experiment cannot establish automatic discovery.

Require at least four wins and 5% lower median paired warm wall against
every control to recommend pool. Report ranges, loading, planning,
calibration and scratch costs. Abort on unexpected verdicts.

## Results

[All 63 target jobs](POOL_RESULTS.md) preserved the reference verdicts.
Of 3,863 target items, 710 had new IDs. Most of the new IDs (626) were
skips or expected failures. The measured transfer is primarily between
versions of familiar tests. The source byte plans kept the pair together
in all three runs.

Grouping beat individual hybrid in seven of seven blocks with 1.219×
median paired speedup. Moving only the mutual information file off the
RFE worker increased wall in all seven blocks, by a paired median 651 ms.
The RFE parallel test itself fell from 1,050 to 60 ms with grouping.
The paired median saving on that worker was 717 ms. This supports a
shared setup effect. The intervention also changes contention and file
collection, so the pool mechanism remains an inference.

Grouping missed the adoption threshold. Ungrouped robust placement
had the lowest median warm wall (7.65 s), closely followed by grouping
(7.74 s). The grouped plan had the lowest median sum of worker elapsed
times (21.40 s), a different objective from minimizing wall. Concurrent
worker seconds are unsuitable as a direct CPU or billing estimate.
In an exploratory comparison, ungrouped robust placement beat individual
hybrid 7/7 but its median paired advantage over whole-file LPT was only
1.015×. A broader holdout should test this simpler policy before relying
on manual affinities.

Calibration took 26.66 s. Cyclic won from scratch at 9.07 s. The
serial references, installation and wheel download are excluded from
job costs. These are local component timings with three fresh processes
per job and upstream parallelism enabled.

## Reproduction

Use isolated environments and a fresh output directory. Run from the
repository root. The last command verifies the archived result offline.

```sh
for v in 1.7.2 1.8.0; do
  uv venv --python 3.12.16 "build/pool-$v"
  uv pip install --python "build/pool-$v/bin/python" -r research/shards/large/requirements.txt "scikit-learn==$v" joblib==1.5.2 threadpoolctl==3.6.0
  "build/pool-$v/bin/python" -m research.shards.large.pool build/pool-local
done
python3 -m research.shards.large.pool_report build/pool-local
python3 -m research.shards.large.pool_report | diff - research/shards/large/POOL_RESULTS.md
```
