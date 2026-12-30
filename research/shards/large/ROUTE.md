# D28 · avoid collecting irrelevant files

Freeze before installing SciPy 1.16.2. D27 had roughly two thirds of
item time in test_filters.py. Test whether three workers can cover the
same ndimage panel with less duplicated collection. Keep the D27 Python,
NumPy, upstream files, legacy random seeding, thread limits, per-phase
checks and independent serial target reference. No historical failure
is designated. Abort on any unexpected failure.

Reconstruct source vectors from the first three D27 cyclic jobs.
For each file choose a nonempty subset of workers. Enumerate all
7 cubed maps using all workers. For each source observation and worker,
sum file phase times plus 50 microseconds per executed item divided by
the file's worker count, plus 50 microseconds per collected item.
The two 50 microsecond charges are fixed modeling assumptions. Choose
the minimum worst predicted load over workers and observations. Break
ties by fewer collected items, then ascending mask tuple. Use source
counts only. Require at least one worker for every file.

Run seven blocks with seed 2053. Compare full-collection cyclic and
individual median hybrid from D27 with routed hybrid and routed scenario
energy. Within a routed file each worker computes its own identical
placement from live IDs for the file and historical costs. Use median
duration LPT or D22 marginal energy, adding the dispatch charge to
both. Check subset collection against the serial reference, shard
agreement among replicas, exact global coverage and all phase verdicts.
No target timings, IDs or outcomes may influence file routing.

Charge routing, publishing, reading, scheduling, launch, all three fresh
worker processes and validation. Show warm wall, first use adding archive
load and reconstruction for profiled arms, and scratch adding prior job
costs. Compare paired medians, ranges and wins. Require four wins and
at least 5% lower paired median warm wall versus both full controls
to favor routed hybrid. Apply the same rule versus routed hybrid for
scenario scheduling. This tests release transfer within a known panel.

## Results and limits

[Routed hybrid](ROUTING.md) cleared the warm threshold against both
controls in all seven pairs. Routing reduced total collected items by
50.6% while keeping the same 5,127 target items. Both reduced collection
and changes to the test assignment can affect these times. Marginal
energy offered essentially no gain over routed hybrid. From scratch,
cyclic still wins because the timing history costs 4.68 seconds.
The file map also has a simple description on this workload. Split
the largest file in two and give both remaining files to worker three.
This experiment cannot establish that minimax search beats that rule.

## Reproduction

Use a fresh output path on a disposable machine without credentials.
The live run uses the committed D27 history, CPython 3.12.16 and upstream
wheel tests. Installation and serial outcome verification are separate
from job wall. The last two commands audit the archived evidence offline.

```sh
uv venv --python 3.12.16 build/d28-env
sed 's/numpy==2.2.5/numpy==2.3.1/;s/scipy==1.15.2/scipy==1.16.2/' research/shards/large/requirements.txt > build/d28-req.txt
uv pip install --python build/d28-env/bin/python -r build/d28-req.txt
build/d28-env/bin/python -m research.shards.large.route build/d28-local.json
python3 -m research.shards.large.route_report build/d28-local.json
python3 -m research.shards.large.route_report | diff - research/shards/large/ROUTING.md
python3 -m unittest research.shards.test_sharding
```
