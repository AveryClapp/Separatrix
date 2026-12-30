# D89–91 · asynchronous counts on three workers

D88 missed the giant file at byte rank two. D87 idled one helper
for 353 ms waiting for a count. Freeze a rule that lets each worker
observe one file without waiting for the others to start work.

Use descending target file size and three workers. Each collects
its first file, atomically publishes the item count and immediately
decides whether to stripe that file by ordinal across the workers.
Use the D84 density interval of 32–128 bytes per item. For total
bytes B and count N, stripe if 3 × r × N > B. Compare cautious
(r = 32) with scout (r = 64). The geometric midpoint minimizes
maximum absolute log error over the interval, since the two endpoint
errors are equal. This does not guarantee balanced execution.
D88 informed the choice to test a less conservative rate.

After each file, until all counts are published, pull ordinary files
from the remaining queue. Only wait when that queue is empty.
Once all counts are available, complete any assigned stripes of
other workers' initial files in byte rank order before taking more
work. Log the number of ordinary claims before this transition.
Reconstruct all three pilots, private work, delayed stripes and
execution order. Enforce the D84 coverage, phase, claim and serial
reference checks. Include all scheduling, collection and worker
costs. Report waits, process spread and first use with calibration.

Compare median individual hybrid, adaptive width, intact byte
dispatch, top-file byte striping, D84 pilot, cautious and scout.
Use the D84 environments and accounting, seven shuffled blocks.
D89 replays arithmetic and conversions (seed 2113), D90 SciPy
signal and matrices (2114), D91 pandas arrays then arithmetic in
a new combination (2115). No designated failures. Require four
wins and at least 5% lower paired median wall versus hybrid per
panel, within 5% of both fixed dispatch variants on each, and at
least 5% lower paired wall versus pilot on D89. Keep warm adaptive
as a separate comparison. These panels have previously measured
components and cannot establish broad generalization.
