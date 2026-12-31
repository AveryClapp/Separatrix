# D183–185 · release setup work to idle peers

D181's unconditional group reduced summed phase time but
concentrated work on one process. D182's 25-file comparison
did not separate grouping from ordinary live claims convincingly.
Test a queue that preserves setup affinity only while peers have
other work.

## Protocol fixed before timing

Use D181's eight-file stress panel first, then D179 and D180's
25-file panels in release order 1.9.0 and 1.8.0. Seven shuffled
blocks each with seeds 10183–10185. Keep three fresh workers,
version pins, global and per-ID seeds, serial reference check,
exact claim and phase checks, skips and expected failures.
No designated failures. Record both monotonic and civil elapsed
time for each job to flag possible clock discontinuities over a
second without filtering any block.

Compare median individual hybrid, static bytes, live bytes,
fixed text group, steal and spread. All except hybrid use no
calibration. Charge hybrid's three historical jobs and extraction
in scratch, profile read in warm and scratch. Include all file
discovery, scheduling, process startup, fixture and phase time.
Neither source timing nor target outcomes affect the cold methods.

Use D179's n_jobs text signal. With a nonempty group leaving at
least two ordinary files, start worker zero on the first marked
file in manifest order and the other two on the largest ordinary
files. Store remaining ordinary work by descending bytes followed
by the rest of the marked files in reverse manifest order.
Worker zero takes the rightmost remaining marked file when
available. All other claims take the leftmost remaining file.
Thus an idle peer can steal marked work immediately when ordinary
work runs out. If worker zero consumes the marked tail, it joins
the front. For spread, start all marked files first in manifest
order with ordinary live claims, then ordinary files by descending
size. Fall back to live byte order if the group is empty or leaves
fewer than two ordinary files.

The interval of unclaimed work shrinks by one per atomic claim,
with no duplicates or intentional idling. For fixed independent
file times, equal worker starts and free dispatch, a work-conserving
list schedule finishes within total work divided by three plus
two thirds of the longest file time. All workers must have been
busy up to the last finishing file's start. Actual process startup,
shared setup and concurrent execution violate those assumptions.
The policy reacts to unknown durations without estimating them.

Require four wins and 5% paired median warm savings against
hybrid and fixed grouping, four wins and 2% against each other
control. Report scratch and active workers touching marked files.
Retain all misses. These panels were selected from past results.

## Implementation and reproduction

A worker appends one owner byte to the claim log under a file
lock. Each cursor reads only newly appended owners. After i
claims with z from worker zero and an initial marked tail of
size k, exactly min(z, k) claims came from the right. All others
came from the left. Every worker therefore reconstructs both
ends without a shared mutable counter. With three workers the
total owner bytes read are at most three times the number of
claims. Replay uses an independent double-ended queue and
compares the ordered indices with each worker's own ledger.
A unit test checks all 81 owner sequences for four claims at
each of five tail sizes.

Use the [D181](FANOUT.md) and [D179–180](POOL_QUEUE.md)
environments and previously checked histories. Warm includes
profile read when required, worker launch, planning, phase
execution, claim reconciliation and verdict checks. Scratch
also includes hybrid calibration and writing. Serial reference
runs are outside both. Elapsed and civil clocks additionally
bracket the whole trial for discontinuity detection.

```sh
for spec in 'fanout 1.9.0' 'latest 1.9.0' 'prior 1.8.0'; do
  set -- $spec
  "build/sk-$2/bin/python" -m research.shards.large.steal "$1" "build/steal-$1.json" || exit 1
  python3 -m research.shards.large.steal_report "$1" "build/steal-$1.json" || exit 1
done
```

Omit the JSON path to replay the included archives. Remeasuring
the setup signals requires the original wheel installations.

## D183 · eight-file stress case

[All 42 runs](STEAL_FANOUT.md) matched 218 verdicts. The fixed
group ran all marked cases on one worker. Steal used all three
in every block, saving 39.60% against fixed grouping in seven
wins. The median longest worker fell from 6.39 s to 3.95 s while
summed phase time increased by 0.74 s. This is the intended
tradeoff when idle peers can help. Steal saved 11.06% against
hybrid, but only 1.45% against static bytes and trailed immediate
spread by 5.02%. It missed the full criterion.

## D186 · combined workload frozen after D183

Test the six D183 arms unchanged on a single larger workload
combining the D179 manifest followed by D181's eight files.
Keep the same thresholds with seed 10186. These files have
already been studied separately. Combining them changes the
balance of parallel setup against other work and may allow
reuse between suites. This is a composition test on known
files. No claim of a new repository holdout.

Create fresh 1.8.0 serial and three byte-routed calibration jobs
on the complete manifest in D181's source environment. Check
all IDs and phases against the concatenated historical source
references before using the combined profiles. Revalidate the
combined 1.9.0 target serial reference against both prior
ledgers in the D181 target environment. Abort on disagreement.
Charge the fresh combined calibration to hybrid scratch. Keep
all source and target jobs, including the clock checks on timed
targets. The signal and grouping use the combined manifest
without reference to its former boundaries.

## D184 · 25 files on 1.9.0

[All 42 targets](STEAL_LATEST.md) matched 3,851 verdicts.
On this manifest no peer stole a marked file in any block.
Steal and fixed had nearly identical warm medians and the
paired comparison favored fixed by 0.07%. Steal saved 7.89%
against individual hybrid and 8.51% against static bytes but
trailed live bytes by 1.56%. The different behavior from D183
shows that the amount of ordinary work matters. The extra
claim logic did not deliver a measurable advantage here.

## D185 · 25 files on 1.8.0

[All 42 runs](STEAL_PRIOR.md) matched 3,863 verdicts. Again one
worker executed every marked file. Steal saved 19.94% against
hybrid and 7.49% against spread. It trailed live bytes by 2.07%
and fixed by 0.44%. These results do not justify replacing live
bytes on this workload. The marked prefix can still be too large
for one worker on a different mix of files, as in D183.

## D186 reproduction

Use fresh output paths with the two D181 environments.

```sh
build/sk-1.8.0/bin/python -m research.shards.large.steal calibrate build/d186-source.json
build/sk-1.9.0/bin/python -m research.shards.large.steal union build/d186.json build/d186-source.json
python3 -m research.shards.large.steal_report union build/d186.json
```

## D186 result and decision

[All 42 combined jobs](STEAL_UNION.md) agreed on 4,069 verdicts.
Exactly two workers handled marked cases in every steal block.
Steal saved 15.08% over fixed and 8.63% over hybrid but lost all
seven comparisons against live bytes by a paired median 3.94%.
It nearly tied spread. Calibration for hybrid cost 30.71 s on
4,074 source cases. Its median scratch time was 42.55 s versus
10.81 s for steal and 10.47 s for live bytes.

The same rule distributed marked files across three workers on
the eight-file panel, one on both 25-file panels, and two on the
union. That adaptation protected against large losses from rigid
grouping. It missed the full adoption criterion on every panel.
An exploratory comparison added after D186 found live bytes beat
hybrid in 26 of 28 paired blocks, with 12.43% median savings on
the union. Keep ordinary live bytes as the cold baseline. Panels
share files, so these are not independent project replications.
No measured job exceeded the one-second clock discrepancy flag.
