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
