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

## D89 result

[All 49 jobs](COMBINED_SCOUT_STRESS.md) preserved 34,671 tests.
Scout replicated only the second file. Cautious saw the same
12,871 items but kept that file intact. Scout beat cautious
and the original pilot in all seven blocks, each at 1.210×.
Median worker spread fell from 3.784 s with pilot to 457 ms.
The extra copies raised collected items from 34,671 to 60,413.

Scout took 8.252 s from scratch and beat warm hybrid in all seven
blocks at 1.251×. Warm adaptive won all seven against scout with
a standalone median of 8.141 s. Its scratch median was 20.156 s.
The threshold was chosen with knowledge of D88. These results
show the mechanism on that workload and need transfer checks.

## D92 · fresh pandas index panel

Before timing these files, freeze a first transfer to a separate
pandas index suite. Include top-level tests/indexes/test_*.py plus
base_class, categorical, datetimelike_, interval, numeric, object,
ranges and string test modules in sorted relative path order.
Exclude ranges/test_setops.py for Hypothesis. Keep the slow marker
in base_class/test_indexing.py. This panel excludes the four
directories used by D35. Use the D32R pandas environments, 2.3.2
to 2.3.3, three fresh parallel byte profiles on the source release
and fresh full serial references on each. Run every target case.
Abort on unexpected phase or ID drift within a release.

Use seed 2116 and seven blocks shuffling cyclic, static bytes,
individual median hybrid, whole-file LPT with three source profiles,
intact byte dispatch, top-file byte striping, pilot and scout.
Use the D34 single-panel accounting with three-profile calibration
and history reconstruction charged only to median hybrid and LPT.
Report paired wall ratios, spread, collection and planning. Require
four wins and at least 5% lower paired median time versus hybrid
and within 5% of both fixed byte dispatch methods. No designated
failures. Keep this separate from the D89–91 criterion.

## D90 result

[All 49 SciPy jobs](COMBINED_SCOUT_SCIPY.md) preserved 4,283
tests. No initial file crossed either threshold. Median maximum
time spent checking for counts dropped from 360 ms for pilot to
0.14 ms for scout. Workers took a median of one extra file before
all three counts were available. Paired wall improved 1.028×
against pilot, with six wins. Scout beat hybrid 7/7 at 1.135×
and lost four blocks to intact byte dispatch at 0.998×.

## D91 result

[All 49 jobs](COMBINED_SCOUT_ARRAY.md) preserved 28,446 cases.
Scout, cautious and pilot all replicated the first file only.
Scout beat hybrid 7/7 at 1.150× and intact dispatch 7/7 at
1.376×. Pilot won all seven against scout, with a small paired
difference (pilot / scout 0.996×). Warm adaptive was fastest
at 6.728 s and took 17.826 s from scratch versus scout's 6.975 s.

D89–91 passed the stated criterion. The strongest cold comparison
depends on the panel. Both pandas panels include the same arithmetic
file, so they provide limited evidence about generalization.

## D89–91 reproduction

Use the [D79–81 environments](STREAM.md#reproduction) and fresh
output paths. The final command per iteration checks the archives.

```sh
for study in scout_stress scout_scipy scout_array; do
  python=build/series-2.3.3/bin/python
  if [ "$study" = scout_scipy ]; then python=build/family-1.17.0/bin/python; fi
  "$python" -m research.shards.large.combined "$study" "build/$study-local.json" || exit 1
  python3 -m research.shards.large.combined_report "$study" "build/$study-local.json" || exit 1
  name=$(printf '%s' "$study" | tr '[:lower:]' '[:upper:]')
  python3 -m research.shards.large.combined_report "$study" | diff - "research/shards/large/COMBINED_$name.md" || exit 1
done
```

## D93 · fresh SciPy numerical methods

Before timing, transfer D92 unchanged to SciPy 1.16.0 → 1.17.0
with NumPy 2.3.1 and the D51 environments. Use seed 2117 and
the same eight methods, charges, checks and thresholds. Take
test modules in integrate and interpolate in sorted relative path
order from 1.17.0, excluding files matching hypothesis, mark.slow,
network, threadpool, workers= or mark.xslow in source. That leaves
banded_ode_solvers, bvp, integrate, tanhsinh, bary_rational,
bsplines, interpolate, ndgriddata, pade, polyint, rbf and rgi.
No designated failures. Retain upstream skips. Abort on drift.

## D92 result

[All 56 target jobs](FRESH.md) preserved 12,447 cases across 61
files including 367 skips or expected failures. IDs were unchanged
between releases. Scout kept all three initial files intact and
beat warm hybrid in seven blocks at 1.223×. It met the criterion.
Intact byte dispatch was fastest cold at 2.124 s versus 2.135 s
for scout. Whole-file LPT won warm in every block against scout
at a median of 1.995 s but cost 8.545 s from scratch.

## D93 result

[All 56 SciPy jobs](FRESH_SCIPY.md) preserved 1,531 target
cases across 12 files, including 27 skips or expected failures.
There were 383 added IDs and 171 removed. Scout replicated no
file and beat hybrid in seven blocks at 1.082×. It met the
criterion. Its cold median was 2.586 s compared with 2.599 s
for intact dispatch. Whole-file LPT won all seven warm comparisons
against scout. The two fresh panels test the no-replication branch
and cannot validate the replication threshold on an unseen giant.

## D92–93 reproduction

Use [D32R's pandas environments](SERIES.md) and [D51's SciPy
environments](FAMILY.md) with fresh output directories. The last
two commands verify the committed data offline.

```sh
for v in 2.3.2 2.3.3; do
  build/series-$v/bin/python -m research.shards.large.fresh build/d92-local || exit 1
done
for v in 1.16.0 1.17.0; do
  build/family-$v/bin/python -m research.shards.large.fresh build/d93-local scipy || exit 1
done
python3 -m research.shards.large.fresh_report build/d92-local
python3 -m research.shards.large.fresh_report scipy build/d93-local
python3 -m research.shards.large.fresh_report | diff - research/shards/large/FRESH.md
python3 -m research.shards.large.fresh_report scipy | diff - research/shards/large/FRESH_SCIPY.md
```
