# D96–98 · learn file costs while running cold dispatch

D94–95 found that calibration dominated profile cost. Can one
complete scout run on the previous release supply a useful schedule
for the next? Freeze the following design before timing.

On the source release run a serial reference and D34's three byte
profiles. Then shuffle seven pairs of plain scout and scout with
per-test protocol recording, seeds below plus 100. Keep only the
first recorded job for planning. Each pair runs every test. Measure
the cost of telemetry including summary construction and writing.
Charge the entire first recorded job from scratch. If the previous
job was already required, only the incremental cost is relevant.
Report that paired difference separately. Repetitions and serial
controls serve validation only.

Summarize each file by count, median observed collection time across
copies, and sums of per-item protocol time for each ordinal residue
modulo two and three. These summaries also determine intact cost.
No individual names or target timings enter this schedule. Reuse
D76's three candidate widths for the heaviest file, pinned stripes,
greedy assignment and four improving passes. Rank at 50 µs per item.
For fixed use this collection model throughout. For learned also
evaluate observed file collection capped at 500 µs per item to bound
one-time imports. Minimize worst excess above the corresponding
single-copy average across the two endpoints. This protects against
a common interpolation between the two collection models. It does
not cover independent file shocks or guarantee target speed.

Use D92–93 environments on pandas indexes (D96 seed 2118) and SciPy
integration and interpolation (D97 seed 2119). Then use the D89
pooled arithmetic and conversion panel (D98 seed 2120) with new
pooled source profiles. These are known panels. Use fresh references
on each release and exact phase, coverage, order and claim checks.
Shuffle seven target blocks of median individual hybrid, whole-file
LPT, D76 adaptive using one byte profile, scout, fixed and learned.
Charge history loading on first use and all required prior jobs
from scratch. Include reading just the summary for fixed and learned.
Report warm and scratch costs, worker spread, profile size and load.
Favor learned for further testing if at least four wins and 5%
lower paired median wall against hybrid and within 5% of warm LPT
and adaptive per panel. Compare to fixed to isolate the effect of
the second endpoint. No failures are designated.
