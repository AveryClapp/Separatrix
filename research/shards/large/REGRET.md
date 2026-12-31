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
