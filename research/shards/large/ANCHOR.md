# D45 · split the dominant file before balancing the rest

Freeze a follow-up on the known D44R panel. This is an engineering
replay, not a new holdout. Retain the D44R environments and explicit
masked-records import for workers. Repeat all measurements with fresh
history and references. Keep all verdict and stage checks.

Order files by maximum historical protocol sum plus 50 µs per collected
item. If the largest file exceeds a third of the sum of file maxima,
assign it to all workers using the D31 within-file scenario rule.
Compute each worker's starting load in every source scenario from its
assigned items plus full file collection. Place remaining files intact
in descending order by the D40 rule on these initial loads. Otherwise
use D40 placement unchanged. Recompute item assignments on target IDs
using D31 rules, without target timings. The cost model assumes the
source split transfers. Charge publication and planning in all runs.

Compare the D36 six controls followed by robust, anchor_one (first
historical profile only), anchor (all three). Shuffle seven blocks
from that order with seed 2070. Favor anchor only with four wins
and 5% lower paired median warm wall versus each alternative.
Charge loading and reconstructing all profiles on first use and the
first job only for anchor_one calibration. No failure is designated.

## Results

[All 63 jobs](ANCHOR_RESULTS.md) preserved the target's 5,554 items
and full verdicts, including six skips or expected failures. Both anchor
variants split only test_linalg.py. The three-observation variant beat
whole-file robust placement 7/7 at 1.192×. It lost every block to
individual hybrid and selective replication. The adoption test failed.

The median gap between first and last worker completion durations fell
from 2.47 s for robust to 0.96 s for anchor. Individual hybrid achieved
0.064 s. Anchor reduced collection from hybrid's 16,662 entries to
6,436 and reduced summed process duration by about a second, yet the
slowest process still determined wall time. Summed process duration
counts concurrent elapsed time and does not measure CPU consumption.

Using one observation reduced calibration from 16.40 s to 5.46 s with
little warm difference. Among the controls in this replay bytes won
from scratch. The D44R compressed arm was absent. The repeated NumPy
panel does not independently establish transfer to another suite.

## Reproduction

Use the two pinned environments from [D36](REPLICA.md) and fresh
paths. The worker prerequisite from [D44R](COLD_NUMPY.md) is automatic.

```sh
build/lib-2.2.5/bin/python -m research.shards.large.anchor build/anchor-local
build/lib-2.3.1/bin/python -m research.shards.large.anchor build/anchor-local
python3 -m research.shards.large.anchor_report build/anchor-local
python3 -m research.shards.large.anchor_report | diff - research/shards/large/ANCHOR_RESULTS.md
```
