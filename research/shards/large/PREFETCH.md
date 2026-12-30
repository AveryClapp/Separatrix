# D145–146 · scheduling restore against uncertain import deadlines

D141 placed all 305 eligible cutoff modules in the startup set
for three workers in the first index block. Restoring them before
launch serializes about 144 ms with the job. Try overlapping the
same admission work with worker startup. This test is limited to
immutable local D129 environments and isolated prefixes.

## Hypothesis and order frozen before timing

Record relative order of ordinary bytecode modification times
in each freshly generated source prefix. Ties use module key.
Sort the D133 cutoff selection by that order. Group by directory
in order of the first selected module in each group, retaining
the selected order within each group. Compare with lexical
directory traversal. Use one background restore thread.
Workers may start before any individual file has been validated.
Only valid files may be published, using an atomic hard link that
cannot overwrite anything. If a worker already created the path,
record the collision and leave it alone. Python can also publish
a compiled file after a successful link. Linking does not prove use.

A simple proxy treats each file as one unit of work with a deadline
at first import. With fixed deadlines and all tasks ready, earliest
deadline first minimizes maximum lateness on one server. Exchanging
an adjacent inversion cannot raise the later of the two latenesses.
Here source completion order only estimates target deadlines,
and grouping can introduce inversions. A last write from concurrent
workers can lag first use. Neither maximum lateness nor elapsed
time is guaranteed to improve.

## Protocol

Seven shuffled blocks each for index and NetworkX, seeds 9115
and 9116. Retain D141–142 environments, source and target references,
scout, live policies, three test workers, writer switch and checks.
Charge source order recording to every prior job. Use standard
full as the eligibility oracle, serial directory cutoff, lexical
background cutoff, chronological background cutoff, and hybrid
with chronological background cutoff. Require each background
arm's links plus recorded collisions to reproduce exactly the
serial cutoff admission. Check every target verdict and event.
Charge manifest and order reads, thread setup, launch and join.
Report background duration separately without double charging it.
Report cold pair, warm target, calibration, restore collisions
and first failure for index. Record launch and teardown explicitly.

Require four wins and 2% median target savings against serial
cutoff on both panels, plus four wins and 5% earlier first failed
call on index. Require four wins and 2% target savings separately
against lexical to credit ordering. Retain every miss.

## Reproduction

Follow [D141](DIRECTORY.md) with local immutable wheels. Relative
order is retained in place of absolute filesystem timestamps.
An offline audit can check order coverage and which files were
eligible, linked or collided. Repeating timestamp observation and
checking source bytes requires the actual installations.

```sh
for spec in 'index d33-env' 'graph nx-3.5'; do
  set -- $spec
  "build/$2/bin/python" -m research.shards.large.transfer_cache "$1" "build/early-$1.json" --prefetch || exit 1
  python3 -m research.shards.large.prefetch_report "$1" "build/early-$1.json"
done
```

## D145 · dateutil replay

[All 35 targets](PREFETCH_INDEX.md) kept 18 failed calls and
two setup errors among 12,447 verdicts. Chronological prefetch
met the overlap criterion. Compared with serial directory cutoff
it saved 4.83% to completion and 19.48% to first failed call in
paired medians. The first failed call arrived at a median 488 ms
versus 596 ms. With both policies using chronological prefetch,
fixture priority saved 60.14% to first failed call against hybrid.

Lexical prefetch also saved 17.65% to first failed call against
serial cutoff. Chronological ordering reduced median collisions
from ten to three files but saved only 0.09% to completion
against lexical. It missed the separate ordering requirement.
Background validation and linking took 243 ms at the median
against 152 ms serially. The benefit came from overlapping work.

## D146 · NetworkX

[All 35 targets](PREFETCH_GRAPH.md) matched 2,244 verdicts.
Chronological prefetch saved 11.78% against serial cutoff on
target wall and 5.03% including the source job. Lexical saved
10.96% and 4.75%. Ordering improved target time by only 0.29%
despite reducing median collisions from six to three. With the
same chronological prefetch policy, single-model dispatch saved
32.70% against individual hybrid, or 16.63% over both jobs.

Both panels met the overlap requirement. Neither cleared the
ordering requirement. Carry lexical prefetch forward as a simpler
control. The prior job paid for timestamp collection in every
arm. Eliminating this expense for lexical needs a new measurement.
These local results include an extra thread during startup. They
do not establish the same effect under tight CPU quotas, over
a network or on other filesystems.
