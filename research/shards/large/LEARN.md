# D96–99 · learn file costs while running cold dispatch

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

## Accounting and limits

For byte-profile controls, read a dedicated JSON input containing
the vectors used by the scheduler. The single-profile input also
includes the first byte job for D76's rate estimate. Charge writing
these inputs from scratch and reading them on first use. Rebuilding
baseline vectors from the audit archive precedes timing these writes,
giving the controls a small advantage. In contrast the recorded job
includes reconstructing its per-file summary from the live results.
The same local disk and filesystem cache serve all policies. Only
the summary goes to the new planner. Validation uses separate full
records. Treat a profile as specific to its manifest and worker count.
Identical residue sums do not imply stable test order across releases.

## D96 result

[All 42 target runs](LEARN_INDEX.md) preserved 12,447 index cases.
The first recorded scout produced a 4,701-byte file. Recording added
16 ms at the paired median. Learned beat hybrid in seven blocks
at 1.293× and scout in seven at 1.056×. It met the warm criterion
but lost every block to three-profile LPT. The collection endpoint
changed six assignments and lost five blocks to fixed. From scratch
scout won at 2.118 s versus 4.026 s for learned.

## D99 · held-out graph algorithms

Freeze transfer to NetworkX 3.4.2 → 3.5, outside the pandas and
SciPy panels used to design the method. Use the 65 test_*.py
modules in classes/tests and algorithms/{assortativity, centrality,
components, operators, shortest_paths, traversal, tree}/tests, sorted
by package-relative path. Both wheels contain the same files.
Use D51's SciPy 1.16.0 environment with NumPy 2.3.1, adding only
the corresponding NetworkX version. Use the same D96 design,
thresholds, upstream selection, seed policy and checks with seed
2121. Retain slow-test skips and verify exact serial verdicts on
each release. No designated failures. Report this separately.

## D97 result

[All 42 target jobs](LEARN_NUMERICAL.md) matched 1,531 target
outcomes after 1,319 source cases. The 938-byte summary changed
three file assignments under the collection model. Learned beat
hybrid 7/7 at 1.114× and fixed 5/7 at 1.043×. It met the warm
criterion. The observed recording difference ranged from −187
to +231 ms. The negative median cannot establish an instrumentation
speedup because changing execution costs can change live claims.
Scout alone won from scratch at 2.604 s versus 5.150 s for learned.

## D98 result

[All 42 target jobs](LEARN_POOLED.md) preserved 34,671 cases
including the 170 additions. The 5,522-byte summary loaded in
0.059 ms. Recording added 72 ms at the paired median. Learned
won all seven warm comparisons against hybrid (1.241×),
whole-file LPT (1.206×) and D76 adaptive (1.087×). Fixed beat
learned in six blocks at a small margin. Scout remained fastest
from scratch at 8.231 s compared with 16.408 s for learned.

D96–98 met the warm screening criterion. These runs do not show
a consistent benefit from using measured collection as a second
endpoint. Both new policies used the same first recorded source
job for every target repetition. [D100–103](CHAIN.md) test the
effect of varying that observation.

## D99R dependency correction

D99 stopped after the 2,183-case source reference. A class-level
pandas import skip removed every collected item from test_group.py,
so file assignment failed before transfer. Install pandas 2.3.3,
python-dateutil 2.9.0.post0, six 1.17.0, pytz 2026.6 and tzdata
2026.6 on both releases. Collection now gives 2,207 and 2,244
items. Restart from scratch with the same files and checks.

## Reproduce

Use the [pandas](SERIES.md) and [SciPy](FAMILY.md) environment
setup commands, including the SciPy 1.16.0 requirements file.
From the repository root, use fresh output folders for each run.

```sh
for v in 3.4.2 3.5; do
  uv venv --python 3.12.16 "build/nx-$v"
  uv pip install --python "build/nx-$v/bin/python" -r build/family-1.16.0.txt "networkx==$v" pandas==2.3.3 python-dateutil==2.9.0.post0 six==1.17.0 pytz==2026.6 tzdata==2026.6
done
for spec in 'index series-2.3.2 series-2.3.3' 'numerical family-1.16.0 family-1.17.0' 'pooled series-2.3.2 series-2.3.3' 'graph nx-3.4.2 nx-3.5'; do
  set -- $spec
  for env in "$2" "$3"; do
    "build/$env/bin/python" -m research.shards.large.learn "$1" "build/learn-$1" || exit 1
  done
  python3 -m research.shards.large.learn_report "$1" "build/learn-$1"
done
```

With no directory argument the reporter audits the committed
data offline, for example

```sh
python3 -m research.shards.large.learn_report index | diff - research/shards/large/LEARN_INDEX.md
```

## D99R result

[NetworkX](LEARN_GRAPH.md) preserved 2,244 target verdicts across
42 jobs. Learned beat individual hybrid in all seven blocks at
1.332×. It missed the warm criterion, taking about 5.5% longer
than whole-file LPT by paired median. It lost every block to
fixed and scout. The second collection estimate moved 49 of 65
files. Relative to fixed, learned cut median worker spread from
455 to 231 ms while increasing summed worker time by 560 ms.
Balancing workers alone can hide additional work. Plain scout
finished in 2.574 s from scratch versus 5.158 s including learned
calibration. As in D97, recording had variable cost of both signs.
