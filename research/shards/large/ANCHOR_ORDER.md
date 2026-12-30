# D158 · reserve an early file under uncertain collection cost

D144 and D154 stopped on a case in tests/base/test_unique.py.
Fix this file as a historical risk signal before seeing D157
outcomes beyond the first three diagnostic runs. Test how much
it costs to require it first on its worker with live dispatch.
This is a targeted constraint. It does not automatically discover
risky tests and cannot guarantee verdict stability.

## Design

Keep source telemetry and target setup identical to D147 with
directory cutoff. Use fresh source scouts and the same three
historical hybrid profiles. Compare individual hybrid, D135 single,
front and anchor. Front moves the file first in single's order
and keeps all files intact. Anchor uses single's split decision
except that the reserved file cannot be split. Keep a striped
leader if selected, then take the two largest remaining files in
single's order plus the reserved file as the private assignments.
Without a stripe take those same three private files. Enumerate
all six assignments. Run the reserved file first on its worker
even if that worker also owns a stripe. Other workers keep the
ordinary stripe-first order. Leave remaining files for claims.

For each permutation, compute three initial loads under each of
D104's setup scenarios. Add each whole file's source protocol and
setup, and the worker's residue plus a full leader setup if
striped. Score by the maximum worker share of summed initial
work over the two scenarios. Each worker's share under common
linear interpolation lies between its endpoint shares, so this
minimizes the maximum initial share over that family. Ignore a
zero-total scenario. Break ties by permutation order from the
reserved file followed by the two ranked files. This bound covers
the modeled initial work only.

Use seven shuffled blocks on mixed pandas with seed 10158. Keep
all D147 checks. Stop on any disagreement and retain worker
context. Require zero prior files on the reserved worker, four
wins and 5% target savings against hybrid, at most 2% regression
against single and four wins with 2% savings against front to
favor the extra placement logic. Report both passing and failing
comparisons. No claim of resolving the Unicode issue.

## Reproduction

Use the [D147 environment and timing boundaries](DIRECTORY.md).
Stock denotes ordinary reporting with the same validated cutoff
cache on every arm. On a failed block the driver attempts to
write a sibling .failure.json with the zero-based block, active
arm and available per-worker collection, selection and phase
records. This file is local and excluded from performance results.
It omits logs and traceback bodies. A partial block may include
stale files for workers that never started.

```sh
build/series-2.3.3/bin/python -m research.shards.large.transfer_cache mixed build/reservation.json --anchor
python3 -m research.shards.large.reservation_report build/reservation.json
```

## Result

[All seven blocks](ANCHOR_MIXED.md) matched the serial references.
Anchor saved 21.10% against individual hybrid on target wall and
11.38% with the source scout included. It trailed single by 1.74%
and front by 0.88%. Both constrained arms guaranteed the same
444 and 445 prior cases for the two variants. The historical
discrepancy did not recur even on the unconstrained controls.

The four blocks where the plans differed all favored front.
This exploratory subset combines striping with the private
assignment decision. It cannot separate their effects. Anchor's
two wins came on identical plans, where claim timing and runtime
variation can still change wall time. Keep single as the general
control. For this specific first-file requirement, front met the
constraint with less scheduling logic. Neither observation
demonstrates a fix for the earlier verdict disagreements.
