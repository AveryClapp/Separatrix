# D135–138 · independent file uncertainty under live claims

The D130–132 diagnostic found no change in the initial assignment
from adding the second global setup model. Test independent changes
in file costs. Keep three workers, D126 writer switching and D129
full local restore identical across **all** scheduling policies.
Freeze before timing.

## Model

Use the D104 summary from one source scout. For each file let T
be total protocol microseconds, N its case count and C observed
collection. The setup interval spans 50N and min(C, 500N). Allow
additional protocol work between zero and

    E = max(2 max(two-way residue sums), 3 max(three-way residue sums)) − T.

This is the extra work if all stripes were as expensive as the
slowest under either division. It is a stress model. It carries no
statistical coverage guarantee. For a split, allow all extra work
to land on one worker, keeping observed residue costs as floors.

Let L and U be T plus low setup, and T + E plus high setup.
Let B be the sum of all L. Rank files by decreasing

    q = U / (B − L + U).

This is the largest possible fraction of original work in one file
under independent intervals. Increasing its cost increases the
fraction, and increasing any other cost decreases it. Break ties
by source order. Compare leaving the leader intact with striping
it cyclically across three workers. Score each choice by its worst
lower bound on makespan normalized by the original total work.

* Intact has score max(1/3, first q).
* For split take the maximum of second q, the heaviest stripe
  fraction (largest three-way residue + E + high setup) / (B − L + U),
  and (1 + 2 high setup / (B − L + T + high setup)) / 3 for
  the leader. The last term charges two extra collections.

The stripe ratio grows with extra work assigned to that stripe and
with setup. The average bound peaks with zero extra protocol work
and maximum leader setup. Although these extrema can disagree,
the supremum of a finite maximum is the maximum of the suprema.
Split only on strict improvement. This minimizes a relaxation over
one split candidate. Mandatory initial private files, startup,
fixture interactions and claim timing can make actual wall worse.

## Evaluation

Use seven shuffled blocks on mixed pandas, NetworkX, SciPy and
pooled pandas in that order, seeds 8111–8114. These are new
cross-release measurements on known panels. Pooled overlaps mixed.
Use D129–132 environments, timing boundaries, serial checks,
property settings and source telemetry. Pooled uses D106 wheels
and reference. No designated failures in these panels.

Compare box, D104 robust (live), D104 single and individual-test
hybrid (median) with the same unrestricted restore. All live arms
read the same scout summary. Preserve every verdict and reconstruct
all initial decisions and claims. Report changes in initial worker
order and striping, paired median target savings, wins, two-job
savings, calibration, planning, process and phase costs. Require
at least four wins and 5% target savings versus hybrid, plus at
least four wins and 2% target savings against each live control,
on every panel to promote box. Assess robust versus single at the
same 2% threshold separately. Do not attribute a hybrid win alone
to uncertainty.

## Reproduction

Follow the [transfer environment and timing protocol](TRANSFER_CACHE.md).
Use a new output path for each measurement. Omit the JSON path
from the report command for offline replay. Median uses three
stored source profiles and pays their separate calibration cost
in scratch totals. The other arms reuse the required source job.

```sh
for spec in 'mixed series-2.3.3' 'graph nx-3.5' 'numerical family-1.17.0' 'pooled series-2.3.3'; do
  set -- $spec
  "build/$2/bin/python" -m research.shards.large.transfer_cache "$1" "build/box-$1.json" --box || exit 1
  python3 -m research.shards.large.transfer_report "$1" "build/box-$1.json" --box
done
```

The unit test independently enumerates 256 corners for each of
20 small profiles and checks the exact order and split decision.

## D135 · mixed pandas

[All 28 targets](BOX_MIXED.md) preserved 51,911 verdicts. Box
changed the initial assignment in every block against single,
including two changes to the split decision. Yet box lost all
seven target comparisons to single, trailing by 2.93%. It beat
hybrid by 20.04% on target and 10.80% including the prior job.
Single beat hybrid by 21.64% and 11.88% respectively. Robust
trailed single by 0.17% despite a different queue every time.

Neither uncertainty rule can pass the four-panel requirement.
Continue the other panels unchanged to check transfer.

## D136 · NetworkX

[The 2,244-case graph panel](BOX_GRAPH.md) changed the split in
all seven blocks. Box saved 26.13% against hybrid but trailed
single by 1.29% and robust by 1.76%. Robust trailed single by
2.48%. All seven paired hybrid comparisons favored each of the
three live schedulers. Planning summed across workers took
roughly 1 ms for each live policy versus 48 ms for hybrid. That
gap alone cannot explain a second of elapsed savings.

## D137 · SciPy

[The numerical panel](BOX_NUMERICAL.md) reproduced all 1,531
verdicts per job. Box saved 8.54% against hybrid yet lost every
block to both live controls. It trailed single by 13.38%. Only
box striped the leader, in every block. Averaged across blocks,
the longest worker exceeded the mean by 209 ms for box and 17 ms
for single. This suggests a specific follow-up isolating striping
from ranking. Robust beat single by 0.40%, below threshold.

## D140 · split ablation frozen after D137

Repeat the D137 protocol on seven fresh SciPy blocks with seed
8116. Keep hybrid, single and box. Replace robust with intact,
which computes the same independent interval ranking as box but
suppresses the three-way split. This is a diagnostic on a panel
selected for a large loss. Require at least four wins and 5%
paired target savings for intact against box, and at most 2%
regression against single. Report all arms. Compute the paired
change in longest-minus-mean worker duration. If box does not
split, count the block anyway and report how often the two plans
actually differ.

## D138 · pooled pandas and overall decision

[The overlapping 34,671-case panel](BOX_POOLED.md) nearly tied.
Box saved 0.04% against single and 0.59% against robust, with four
wins each. Single beat hybrid in seven blocks by a paired median
16.72%. Both uncertainty criteria missed on every panel. Retain
single as the live control for subsequent work. No default changes.

[Elapsed-time accounting](BOX_BUDGET.md) bounds what redistribution
alone can do. Single's longest worker exceeded the average by at
most 1.04% of target wall across all 28 jobs. At fixed summed worker
duration and outside cost, even free, perfect balance would have
missed 2% everywhere. In mixed pandas the average gain against
hybrid was 3.62 s, including 1.70 s in worker time outside test
phases and 1.26 s from reduced imbalance. The live baseline
leaves more scope for removing work than for balancing it.

```sh
python3 -m research.shards.large.box_budget | diff - research/shards/large/BOX_BUDGET.md
build/family-1.17.0/bin/python -m research.shards.large.transfer_cache numerical build/intact.json --intact
python3 -m research.shards.large.transfer_report numerical build/intact.json --intact
```

## D140 result

[Fresh SciPy blocks](INTACT_NUMERICAL.md) reproduced the D137
loss. Box trailed single by 12.42%, losing all seven comparisons.
Keeping its ranking and suppressing the split changed all seven
plans and saved 5.91% against box in seven wins. The longest
worker's excess over the mean fell by a paired median 179 ms.
Intact still trailed single by 4.02% and missed its 2% guardrail.
This implicates striping in part of the loss while leaving a
disadvantage from the ranking under these conditions. The two
paired medians cannot be added to estimate a mediated effect.
Keep single as the live baseline.
