# D82 · dispatch files before the first failure

Replay D33's known pandas dateutil failures with D74's environment
and checks. D74 knew two historical files contained dateutil in
test IDs. Test whether collecting those files first can reduce
detection time. This is a mechanism test on previously observed
failures. It cannot establish regression prediction.

Order by descending target file bytes. After each whole file,
claim another as in D79. Compare unprioritized dispatch, stable
dateutil ID priority within each file and the same priority plus
moving files with matching historical IDs first (hint). The latter
uses only source IDs for the file signal and pays full historical
calibration and loading from scratch. Other dispatch variants
use no history. Charge scheduling from before reading sizes.
Validate exact phases, claims, execution order, failure identities
and report timestamps. Run through completion.

Shuffle median hybrid, median_first, bytes, bytes_first, D74
prefix_first, dispatch, local and hint over seven blocks with seed
2107. Require four wins and 5% lower paired median warm detection
against every control and at most 5% higher paired median complete
wall versus bytes_first to favor hint. Include cold costs.

## Result

[All 56 jobs](STREAM_FAILURE_RESULTS.md) finished all 2,848 tests
and reproduced all three failures. Hint reached the first failed
call in 794 ms versus 1,265 ms for individual hybrid, 863 ms for
bytes_first and 859 ms for prefix_first. It won seven blocks against
each control, with paired median ratios of 1.595×, 1.085× and
1.086× respectively. Its paired median full wall relative to
bytes_first was 0.986×. The warm criterion passed on this replay.

In all seven blocks hint, bytes_first and prefix_first reported the
same US/Pacific describe case first. Local and dispatch both reached
the timezone fillna failure first in all blocks. Prioritizing matching
IDs only after choosing a file left local detection at 914 ms.
The result depends on a known dependency change and matching IDs
in the affected file. All runs share the same three known failures.

Bytes_first remained fastest from scratch at 863 ms. With the full
profile cost charged, hint took 10.634 s. Existing IDs sufficed for
the hint. An ID-only collection would have a different calibration
cost, which this experiment did not measure.

## Reproduction

Use [D33's environment](DATEUTIL.md). The first call measures at
a fresh path. Repeating with an existing path verifies and prints
the local result. The final command verifies the committed archive.

```sh
build/d33-env/bin/python -m research.shards.large.stream_failure build/stream-failure-local.json
python3 -m research.shards.large.stream_failure build/stream-failure-local.json
python3 -m research.shards.large.stream_failure | diff - research/shards/large/STREAM_FAILURE_RESULTS.md
```

## D83 · measure the cost of collecting IDs alone

Freeze a cost sensitivity study before measuring. Use D32R source
pins and seven fresh single-process collect-only invocations.
Require exactly the historical ordered IDs without any test reports.
Include writing an ID-only JSON file in calibration and measure
reading it back once per job. Keep D82's observed warm hint and
bytes_first detection times fixed. Model the minimum integer reuse
count at which median calibration plus one median read per use is
strictly cheaper than the sum of paired median detection savings.
Report detection and full completion separately. This models
repeated identical workloads without invalidation. It does not
establish a practical reuse rate or measure a new target job.

[Seven source collections](ID_COST.md) each reproduced all 2,848
IDs. Collecting and writing them cost 426 ms at the median. Under
the fixed D82 replay, modeled first detection fell to 1.220 s
including this charge, still slower than 863 ms for bytes_first.
At 66.91 ms paired savings per use after reading, detection breaks
even on use seven. Full wall needs 21 uses. These thresholds assume
no ID refresh. A historical ID list already emitted by a passing
job would avoid the dedicated collection cost.

Use the D32R passing environment and a fresh result path. The
second command checks both the D82 and D83 archives.

```sh
build/series-2.3.2/bin/python -m research.shards.large.id_cost build/id-cost-local.json
python3 -m research.shards.large.id_cost | diff - research/shards/large/ID_COST.md
```
