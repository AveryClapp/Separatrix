# D110–113 · reuse the warning configuration between tests

D109 found little imbalance left in live scout on mixed pandas.
A diagnostic cProfile run of three scout workers on the pandas
index target counted 317,752 calls to warnings.filterwarnings
for 12,447 items and 0.676 aggregate profiled seconds inside it.
Profiling changes timings. Treat these numbers as motivation only.

## Frozen design

Test an opt-in, process-local one-entry cache for pytest 8.3.5
on CPython 3.12. Key by ordered incoming warning filters and both
ordered pytest configuration lists. On a miss let pytest perform
the transformation. On a hit restore its output in place and
invalidate warning registries. Every item still runs pytest's
warning capture, per-item marks, fixture protocol and report hooks.
No mutation of wheel sources or suppression of warnings. Limit
this experiment to single-threaded warning configuration with
stable warning categories. Do not enable the patch in normal CI.

On D104 indexes, D105 numerical and D108 mixed pandas, reuse the
same paired source observations. Shuffle individual hybrid, scout,
cached scout, robust live and cached robust live in seven fresh
blocks per target, using D104–108 seeds plus 1000. Count hits and
misses in each cached worker. Rerun an independent serial target,
verify against the archived reference, and reuse every live check.
Charge first use and scratch costs as in D104–108. Require four
warm wins and 5% paired median wall savings for each cached method
against its own control on each panel to recommend adoption.
Report negative outcomes and distinguish gains against hybrid from
the marginal effect of caching. No designated failures here.

For D113 replay the three known D82 pandas failures using seed 3107.
Shuffle hybrid, bytes, bytes_first, hint and cached hint. Compare
first failed call, full wall, and scratch costs with D82's load and
calibration rules. Require all historical IDs, phase verdicts,
failure identities and report timestamps. Require four wins and
5% lower paired median detection than uncached hint, with at most
2% paired median full-wall regression. No unseen failures are tested.

## Reproduction

Use [D104–108 target wheels](LIVE.md) and [D82](STREAM_FAILURE.md)
for the failure replay. Use fresh paths for measurements. Existing
paths trigger replay. Omit the path to verify committed evidence.

```sh
for spec in 'index series-2.3.3' 'numerical family-1.17.0' 'mixed series-2.3.3'; do
  set -- $spec
  "build/$2/bin/python" -m research.shards.large.filter_study "$1" "build/filter-$1.json" || exit 1
done
build/d33-env/bin/python -m research.shards.large.filter_failures build/filter-failures.json
python3 -m research.shards.large.filter_study mixed | diff - research/shards/large/FILTER_MIXED.md
python3 -m research.shards.large.filter_failures | diff - research/shards/large/FILTER_FAILURES.md
```

D110 had one preliminary cached scout run to validate telemetry.
Each cached job starts with empty caches. Counts include collection
and session hooks. The cache wraps a private pytest hook dependency
and uses CPython's private filter invalidation function. It assumes
ordinary sequences of immutable filter entries and stable warning
functions. The experiment compares test verdicts. It does not
certify arbitrary warning handlers or concurrent filter changes.

## Results

All 105 transfer jobs preserved the serial verdicts. All 35
[D113 replays](FILTER_FAILURES.md) preserved the three failure IDs
and completed all 2,848 tests. No cache comparison met the 5%
threshold. The table gives paired median warm savings.

| Panel | Cached scout vs scout | Cached robust vs robust | Cached robust vs hybrid |
|:--|--:|--:|--:|
| [Indexes](FILTER_INDEX.md) | 4.51% | 3.02% | 21.84% |
| [Numerical](FILTER_NUMERICAL.md) | 1.25% | −2.33% | 14.29% |
| [Mixed](FILTER_MIXED.md) | 3.36% | 2.51% | 26.89% |

On mixed pandas, cached robust won seven blocks against uncached
robust with only three misses per job at the median. It still cost
23.08 s from scratch versus 11.46 s for cached scout. On the
historical replay caching saved 0.49% on full wall and increased
detection time by 0.61%. The first failure occurs before most
repeated setup. Keep this private-API optimization experimental.
