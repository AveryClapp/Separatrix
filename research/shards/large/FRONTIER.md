# D187–191 · hedge the early file claims

D186 found that the strongest simple competitor to individual
hybrid was a live queue ordered by file size. Historical costs
can expose expensive small files but can miss a newly expensive
fixture. Test a schedule that hedges across both signals before
the next timing runs.

For each of three historical protocol vectors use summed file
time plus 50 microseconds per case as in D179. The fourth vector
is current file bytes. At position k, the best k files for a
single vector would cover its k largest entries. Subtract the
mass of our proposed k-file prefix from that ideal and divide
by the vector total. Pick the next file minimizing the largest
of those four shortfalls, then their sum, then manifest order.
The first three selections are initial worker assignments.
Remaining files go to workers as they finish. This minimizes
one-step worst missed mass given the fixed prefix. There is
no guarantee for elapsed time, future positions or correlated
fixture work. Exact integer comparisons take quadratic time in
file count for fixed scenario count.

Compare median individual hybrid, live bytes, D179 ungrouped
peak historical share without its unused text scan, and frontier.
Use fresh shuffled blocks, seven per panel, seeds 10187–10191
in order on D186 union, NetworkX, SciPy, pooled pandas and
D181 fanout. Existing manifests, new timing runs with transfer
from older releases. No independent project holdout or designated
regression in these panels. Freeze the rule across projects.
Require at least four wins and paired median warm savings of
5% against hybrid and 2% against each live control per panel.
Retain misses. Report how much the initial assignments changed.

Keep three workers, all cases, pins, independent serial checks,
per-ID seeds and full phase and claim checks. Include profile
reads, routing, process and fixture costs. Add all three source
jobs and profile extraction and writing to scratch for every
history arm. Live bytes pays no calibration. Exclude serial
validation references. Flag civil versus elapsed differences
over one second without dropping runs.

## Reproduction

Use the original pinned [compound](STEAL.md), [transfer](LEARN.md)
and [fanout](FANOUT.md) environments. Each process rebuilds its
history from the archived calibration. Choose unused output paths.

```sh
for spec in 'union sk-1.9.0' 'graph nx-3.5' 'numerical family-1.17.0' 'pooled series-2.3.3' 'fanout sk-1.9.0'; do
  set -- $spec
  "build/$2/bin/python" -m research.shards.large.frontier "$1" "build/frontier-$1.json" || exit 1
  python3 -m research.shards.large.frontier_report "$1" "build/frontier-$1.json" || exit 1
done
```

Omit the JSON path to audit an included archive. Offline replay
uses exact fractions and recomputes full prefix sums independently
of the scheduler's running deficits and common denominator.

## D192 · failure transfer

Repeat on the D161 pandas Index dependency regression with seed
10192 and coordinator notification for every arm. Apply the
same dateutil fixture and within-file priority as D161 to all
three live queues after ranking, leaving hybrid unchanged. Use
the same warm completion criteria and additionally require four
wins and 5% paired median savings in time to first received failed
call against every control. Count setup errors separately, verify
every event, include profile reads and retain full execution.
This tests the marginal value of queue order with a known
dependency change. It cannot measure discovery of unknown causes.

## D187 · scikit-learn 1.8.0 to 1.9.0

[All 28 jobs](FRONTIER_UNION.md) matched 4,069 verdicts.
Frontier beat individual hybrid by a paired median 10.41% in
seven wins. It trailed live bytes by 0.33% and lost every
block to historical peak share. A diagnostic added after
seeing D187 found that the longest worker finished on the
small KD-tree file in all seven frontier jobs. Frontier moved
that file from 30th to 22nd. Peak reduced the median worker
gap from frontier's 766 ms to 23 ms. Its exploratory 14.13%
against hybrid and 2.52% against live bytes each held in seven
blocks. Peak still cost 40.58 s from scratch against 10.31 s
for live bytes. The exploratory control and last-file checks
are included for subsequent panels too.

## D188 · NetworkX 3.4.2 to 3.5

[All 28 jobs](FRONTIER_GRAPH.md) matched 2,244 verdicts across
65 files. Frontier beat hybrid by 30.17% in seven wins. The
median process gap fell from 614 ms to 32 ms and summed phase
time fell from 4.65 s to 3.42 s. Live bytes reached a similar
30 ms gap. Frontier gained only 0.02% against it and 0.62%
against peak. Neither history policy repaid calibration in a
single target job relative to live bytes.

## D189 · SciPy 1.16.0 to 1.17.0

[All 28 jobs](FRONTIER_NUMERICAL.md) matched 1,531 verdicts
including 383 new IDs. Frontier beat hybrid by 11.54% and live
bytes by 3.29% in seven wins each. Peak in turn beat frontier
in every block, reducing the median process gap to 13 ms and
saving 9.71% warm against live bytes. Charging the 8.98 s
calibration still put peak behind live bytes by nearly 9 s.

## D193 · new SciPy optimization holdout

Freeze after D187–189 and before running these files. Use the
D189 environments on a disjoint scipy.optimize suite. Under
optimize/tests use test_NAME.py in the following order.

```
bracket chandrupatla zeros _root minpack _numdiff lsq_linear
least_squares nonlin tnc isotonic_regression linear_assignment
slsqp constraints linesearch nnls hessian_update_strategy
_spectral trustregion_exact
```

No prior measurements on this suite in this study. Use all
19 files for fresh source calibration with three static byte
jobs on 1.16.0 and a new serial target ledger on 1.17.0.
Check every run against the corresponding serial reference.
Abort on drift and document any exclusions. Keep D187 controls
and frontier thresholds unchanged. Seed 10193. This time also
test peak prospectively. Require four wins and paired median
warm savings of 5% versus hybrid and 2% versus both live bytes
and frontier. Report scratch regardless. A new suite within a
known repository tests transfer beyond the files motivating the
hypothesis.

## D190 · pooled pandas 2.3.2 to 2.3.3

[All 28 jobs](FRONTIER_POOLED.md) matched 34,671 verdicts.
Frontier lost all seven blocks against hybrid by a paired median
5.08%. Summed process time fell by 6.37 s but the worker gap
grew from 191 ms to 4.09 s. Every whole-file arm finished on
the same arithmetic datetime64 file in every block. It was
already first for both history queues. Moving it earlier cannot
fix the remaining imbalance. This workload calls for splitting
individual files.

## D191 · scikit-learn fanout

[All 28 jobs](FRONTIER_FANOUT.md) matched 218 verdicts. Frontier
beat hybrid by 12.41% in seven wins. Its paired 0.28% against
live bytes and loss of 0.61% against peak missed the criterion.
Across D187–191, frontier won 28/35 warm blocks against hybrid.
All seven losses occurred on the largest panel. Live bytes won
all 35 scratch comparisons against frontier.

## D192–193 reproduction

Use the D161 target and the two D189 environments. The first
command measures and audits Index. The next two generate a new
calibration and measure the optimization holdout. The last
command independently audits that holdout.

```sh
build/d33-env/bin/python -m research.shards.large.frontier_feedback build/d192.json
build/family-1.16.0/bin/python -m research.shards.large.optimize build/d193-source.json
build/family-1.17.0/bin/python -m research.shards.large.optimize build/d193.json build/d193-source.json
python3 -m research.shards.large.frontier_report optimize build/d193.json
```

Run frontier_feedback with no arguments or frontier_report
with only optimize to audit the included records.

## D192 · pandas Index dependency regression

[All 28 jobs](FRONTIER_INDEX.md) reproduced 18 failed calls
and two setup errors among 12,447 verdicts. The coordinator
received the first failed call at a median 748 ms for frontier
and 1,499 ms for hybrid. Frontier saved 50.64% paired on that
event and 17.99% on completion against hybrid. All three live
queues put the same three fixture-related files first. Live
bytes reached the event at 745 ms without calibration. The
comparison supports fixture priority here and provides little
evidence for adding history to it.

## D193 · optimization holdout result

[All 28 jobs](FRONTIER_OPTIMIZE.md) matched 1,301 verdicts on
the 19 new files. No exclusions. Both hypotheses missed. Hybrid
finished in a median 5.73 s. Frontier trailed it by 22.27% paired
and peak by 19.52%. Each won once. Peak saved 2.09% against
live bytes warm but paid 33.38 s in calibration. In all 21
live jobs the longest worker ended on test_least_squares.py,
already first in both history queues. D190 and this new suite
show the same limitation of indivisible file scheduling.

The four warm wins by panel against hybrid in D187–191 should
be read alongside the two losses on pooled pandas and SciPy
optimization. Whole-file scheduling can lose on both large
and small suites. Case count alone cannot select a policy.
