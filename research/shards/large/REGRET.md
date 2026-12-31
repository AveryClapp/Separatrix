# D174–177 · protect relative import value across startup speeds

D172–173's worst absolute value always optimized for the slowest
validation scenario. This deferred many modules even in blocks
where chronological publication had almost no collisions. Ask
how much of the achievable benefit is lost at each speed instead.
Freeze the rule and thresholds before new measurement.

## Model

Keep the D172 candidate set, unit costs and weights. For each
rate v in {0.4, 0.5, 0.6, 0.7}, compute the D172 optimal deadline
prefix and append the deferred imports. Add chronological merge
as a fifth candidate. Let O(v) be the heap optimum total weight
at v. For each candidate compute V(v), the weight actually
scheduled by its modeled deadlines, including deferred modules.
Maximize the minimum V(v) / O(v) over positive optima. This
minimizes worst fractional regret among the five schedules.
Use exact ratios and break ties toward merge, then higher rate.
When every optimum is zero use merge. The guarantee only covers
the finite grid, candidate family and nominal slot order. Batch
reordering, missing modules and nonuniform costs remain outside
the model. No target observation informs a decision.

## Test

Run fresh shuffled blocks on pandas Index, NetworkX, SciPy and
mixed pandas with seeds 10174–10177, seven per panel. The first
two are repeat timing panels. The other two have not been used
for the D172 deadline experiment. Use D172 fixture priority on
Index and elastic placement otherwise. Compare regret, point
and merge with the same background implementation and serial
full as eligibility reference. Include individual hybrid with
regret on every panel and single with regret on passing panels.
Keep D172 cache checks, full phase and claim ledger, deterministic
mixed property settings and failure context. Stop a panel on drift.

Require four wins and 2% paired median target savings for regret
against both point and merge, plus four wins and 5% versus hybrid.
On Index require four wins and 5% earlier coordinator receipt of
a failed call against each. Report the point versus merge repeat
and retain all misses. Charge all candidate planning before
launch. Report modeled choices and empirical costs separately.

## Reproduction

Use the [D172 timing and trust boundaries](TIMELY.md) and
[D129 immutable environments](TRANSFER_CACHE.md). Build a new
empty cache for each scout. Each target starts from a separate
empty directory and only reuses verified files from that block.
All background arms offer the same quorum set. The full serial
arm provides the independent eligibility check. The hybrid's
three historical runs are charged in scratch, and every arm
includes launch, planning, execution, verification and any
remaining restore work in target wall. These are local costs.
No network or provider queue time is modeled.

```sh
mkdir build/regret || exit 1
for spec in 'index d33-env' 'graph nx-3.5' 'numerical family-1.17.0' 'mixed series-2.3.3'; do
  set -- $spec
  "build/$2/bin/python" -m research.shards.large.transfer_cache "$1" "build/regret/$1.json" --regret || exit 1
  python3 -m research.shards.large.quorum_report "$1" "build/regret/$1.json" --regret || exit 1
done
```

Omit the JSON path for offline replay. The fractional regret
unit test checks per-rate optimal values against every permutation
on twelve small inputs with nonconsecutive source ranks. The
archived report reconstructs every schedule and retains the
modeled ratios alongside actual publication collisions.

## D174 · Index regression

[In every block](REGRET_INDEX.md) relative regret picked 0.4,
reproducing D172's pessimistic order. Its worst modeled fraction
was at least 91.79%, versus about 1.38% for merge. Yet it had
76 median collisions against one for merge and lost all seven
receipt comparisons to both merge and point. The surrogate
strongly favored the wrong policy here. Its low-speed scenario
assumes workers outrun a chronological stream almost immediately.

With matched regret scheduling, fixture priority saved 60.54%
to receipt and 15.87% to completion against hybrid. The point
versus merge repeat saved only 0.79% to receipt in four wins.
The earlier 3.14% exploratory difference did not persist at that
magnitude. All 35 targets reproduced the same failed calls and
setup errors.

## D175 · NetworkX

[All 42 jobs](REGRET_GRAPH.md) agreed with 2,244 serial verdicts.
Regret again selected 0.4 in every block. It trailed point by
2.59% and merge by 2.56%. The repeat comparison of point against
merge reversed the small earlier gain, with a 3.06% loss and
three wins. Both comparisons include mixed signs across blocks.
Elastic saved 33.96% against matched hybrid and 1.37% against
matched single. Median collisions reached 108 with regret and
one with merge.

## D176 · SciPy

[All 42 targets](REGRET_NUMERICAL.md) agreed with the serial
ledger. Elastic with regret saved 14.81% against hybrid and
lost to point in all seven comparisons. Regret again selected
the slowest scenario throughout. Its 67 median collisions
exceeded merge's three. Both single and elastic left all files
intact, yet elastic trailed single by 6.51% with matched regret.
Wall variation can be substantial even for equivalent placements.

## D177 · mixed pandas

[All 42 jobs](REGRET_MIXED.md) matched 51,911 target verdicts.
Elastic used width two every time. Single chose three six times
and one once. Elastic with regret saved 22.56% against matched
hybrid and 0.83% against matched single. Holding elastic fixed,
regret saved 0.37% against merge and trailed point by 1.43%.
Point's paired comparison against merge was negative despite a
smaller unpaired median. The predeclared paired comparison stands.

All 28 scouts across the four panels selected 0.4. Normalizing
the objective by achievable value did not correct the pessimistic
assumption. The nearly collision-free chronological schedules
suggest the assumed deadline grid gives too much influence to
unrealistic slowdowns. Retain merge as the simple control. The
wins over hybrid under identical background policies do not
establish a benefit from regret.
