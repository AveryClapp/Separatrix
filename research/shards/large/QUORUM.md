# D168–171 · use spare startup time for shared imports

D145 background restore lasted 242.97 ms at the median and the
first failed call arrived at 488.04 ms. The D133 cutoff charged
all validation time to the critical path. With overlap, some
additional transfers could finish before the workers need them.
Others could consume resources without saving any compilation.

## Rule fixed before fresh runs

Keep the timestamp-ordered D145 core above 14,173 bytes. After
that core, consider smaller modules in the same timestamp order.
Let m count source workers observing the module at session end.
Model the compilation work saved by size s times the number of
workers that need it. Allow one source observation to disappear
at transfer. The least modeled work saved is s max(0, m − 1).
Admit an extra module only if this exceeds D133's cutoff. This
uses that threshold as a heuristic price in byte units. The
original fit estimates serial wall time, not CPU time per worker.
The decision is robust to one missing observation in the proxy
only. The directory restorer groups files by first directory
occurrence, so finish the core in a separate pass before starting
the tail. Keep atomic publication and all eligibility checks.

Compare early (core only), half (all extras above half the
cutoff), quorum (the rule above) and all (every extra). Use
serial full as a reference for the eligible set. Run individual
hybrid with quorum on every panel. On the dateutil regression use
D120 fixture priority with all five cache policies, delivering
D159 coordinator notifications on every arm including hybrid.
On passing panels use D162 elastic with all five policies and
add D135 single with quorum. Keep the source protocol, trusted
local cache, property and ledger checks of D145. Use three
workers and seven shuffled blocks each on dateutil index,
NetworkX, SciPy and pooled pandas, seeds 10168–10171. Keep
negative comparisons. No target observations determine admission.

Require four wins and 2% paired median target savings over each
background cache control, plus 5% versus matched hybrid. For
index additionally require four wins and 5% faster coordinator
receipt of a failed call against each. Record setup errors and
full completion, without stopping on the first failure. Include
profile read and launch in feedback and the entire join in wall.
Report calibration, source telemetry, planning, worker, phase
and cache costs. These are new trials on known panels.

## Reproduction

Use the [D129 releases and cache restrictions](TRANSFER_CACHE.md)
and [D145 collision audit](PREFETCH.md). Keep both installations
immutable and generate caches inside the experiment. Use a new
output directory on each run. Omit the file argument from the
second command in the loop to audit checked-in archives.

```sh
mkdir build/quorum || exit 1
for spec in 'index d33-env' 'graph nx-3.5' 'numerical family-1.17.0' 'pooled series-2.3.3'; do
  set -- $spec
  "build/$2/bin/python" -m research.shards.large.transfer_cache "$1" "build/quorum/$1.json" --quorum || exit 1
  python3 -m research.shards.large.quorum_report "$1" "build/quorum/$1.json" || exit 1
done
```

Every source starts with a new empty bytecode prefix. Every
target uses a fresh prefix and can only reuse eligible files
from its source block. Warm target wall includes transfer and
verification. Pair includes generating that source cache. Scratch
adds three historical profiles and serialization to hybrid. There
is no network transfer or external CI notification in these trials.
The coordinator receives provisional events on the local machine.

## D168 · pandas Index regression

[All 42 target jobs](QUORUM_INDEX.md) reproduced the known
failures and setup errors. With matched quorum admission, fixture
priority saved 58.71% to first received failed call and 15.12% to
completion against hybrid. Median receipt was 450 ms versus
1,121 ms. The benefit of changing admission alone was small.
Versus early the savings were 1.11% to receipt and 1.27% to
completion. Against half, receipt slowed 0.45%. Quorum typically
removed just one file from half. The criterion missed.

Of 114 median extras offered with fixture priority, 63 already
had a destination when publication was attempted. Offering all
extras produced a median 402 collisions and only 26 extra links.
The sequence of validation relative to worker imports could be
more important than extending the queue.

## D169 · NetworkX

[All 49 targets](QUORUM_GRAPH.md) agreed on 2,244 cases.
Quorum removed a median 44 offers from half and changed every
selection. Elastic with quorum saved 31.47% against matched
hybrid and lost 1.06% against matched single. Holding elastic
fixed, quorum trailed half by 1.12% and saved just 0.72% over
early. Of 182 median extras offered, 96 encountered existing
destinations. The criterion missed.

## D170 · SciPy

[Quorum](QUORUM_NUMERICAL.md) saved 3.38% against early in five
wins and 21.07% against matched hybrid in seven. Savings against
half and all were 1.43% and 1.22%, below the required 2%. Single
with quorum was 0.13% faster than elastic with quorum by the
paired comparison. Restoring every extra linked fewer additional
modules at the median than attempting the smaller quorum set.

## D171 · pooled pandas

[All 49 targets](QUORUM_POOLED.md) matched 34,671 verdicts.
Elastic with quorum saved 19.22% against hybrid and 1.11% against
single. Extending the queue saved 0.60% against early, but trailed
half by 0.26% and all by 0.14%. No panel met the full criterion.
The larger gains against matched hybrid arise with different
test placement under the same admission rule. They cannot be
attributed to the extra file selection.
