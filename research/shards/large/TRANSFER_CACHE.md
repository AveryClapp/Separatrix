# D129–132 · cross-release bytecode reuse under a byte budget

D126–128 used the same installed target twice. Test whether moving
ordinary bytecode from the preceding release still helps when
installation paths and tests change. Freeze these rules before
examining target timings.

## Setup

Use three workers and the D120 pandas dateutil failure replay
(D129), D107 NetworkX (D130), D105 numerical (D131) and D125 mixed
pandas (D132). Use the pinned source and target environments and
serial references. Repeat serial validation on both releases.
Run seven fresh source scouts per panel, recording per-test protocol
costs, fixture phases and file collection. Each scout gets an empty
isolated bytecode prefix with all workers writing. Observe modules
present at pytest session start and finish. Save the compact profile
as in D96. Use the D125 deterministic property settings on both
mixed releases. Retain all ID, phase, order, claim, property and
failure checks. Stop on drift.

A source cache is local, generated inside this experiment and
trusted only for that block. Never consume a downloaded cache.
Before reuse require CPython 3.12.16, the same magic number,
ordinary unoptimized timestamp bytecode, matching header metadata
and identical source bytes. Map site-packages into the new virtual
environment. Reuse standard library and harness paths in place.
Exclude pytest rewritten files and everything outside these roots.
Skip changed or missing files. Use hard links into a fresh target
prefix on the same filesystem. Charge validation and linking to
the target. The budget measures logical bytes linked, not I/O
or transfer time over a network.

## Decision rule

For each ordinary source cache file, count workers with its module
present at session start and again at finish. The sum is a proxy
for shared import work, with extra weight for early modules.
Rank by decreasing count, breaking ties by larger bytecode size
and then path. Greedily admit files that fit a budget of half
the source ordinary bytecode bytes. Discard invalidated selections
without backfilling. Compare to largest-first at the same budget,
unrestricted reuse and no reuse. This proxy assumes compilation
cost proportional to bytes and values startup work twice. It is
an approximation to value per byte, not a wall-time guarantee.

## Comparisons

Each source block feeds five independent target jobs. Shuffle
with seeds 6111–6114. Use live dispatch under each reuse rule
with D126's writer switch. Compare individual hybrid with full
reuse and the same writer switch. Use D120 fixture priority for
the failing target and D104 robust live placement using the current
block's recorded summary on passing targets. Use the same three
historical hybrid profiles as in D121–125. Include load time on
every use. Also report the cost of a required source job plus
target and separate calibration costs. The bytecode controls share
the same source job. No reusable artifacts are assumed before it.

Require at most half the bytes offered, at least four wins and
5% paired median savings against no reuse, and at most 5% paired
median regression versus full reuse on each panel. Report the
size-only control, hybrid, first failure and complete wall
separately. Count first failed calls and setup errors independently.
Reuse has no effect on test selection. Report misses and any
profile or materialization overhead.

## Reproduction

Use the [D96–99 environments](LEARN.md), [D120 regression
environment](FIXTURE.md) and [D125 mixed settings](BYTECODE.md).
Each target interpreter launches the corresponding pinned source
interpreter from the build directory. All installed wheels must
remain immutable for the duration. Measure into fresh paths.
An interrupted run leaves a partial file for diagnosis only.

```sh
for spec in 'index d33-env' 'graph nx-3.5' 'numerical family-1.17.0' 'mixed series-2.3.3'; do
  set -- $spec
  "build/$2/bin/python" -m research.shards.large.transfer_cache "$1" "build/cache-$1.json" || exit 1
  python3 -m research.shards.large.transfer_report "$1" "build/cache-$1.json"
done
python3 -m research.shards.large.transfer_report index | diff - research/shards/large/TRANSFER_INDEX.md
```

The target clock includes loading and sorting the inventory,
validating files, linking, reading the scheduling profile and
running workers through verdict checks. The source clock includes
instrumentation, summary generation and inventory writing.
Interpreter launches for the experiment coordinator, temporary
directory cleanup, prefix enumeration after the target, serial
controls, and offline checks are outside job time. In the no-reuse
arm the source still pays for observation. Pair totals model
a required prior job. They do not justify adding a source job
solely for reuse. Prior hybrid calibration is reported separately.

Archives retain the relative module inventory and worker presence
masks, admitted paths, all timing records and assignment evidence.
Offline checks reconstruct the selection and ensure every arm
admits the intersection of that selection with the full arm's
validated paths. The installed files and compiled code are not
distributed. Rechecking the source bytes requires a fresh run.
The timestamp header check intentionally rejects identical sources
whose installation times differ. Successful linking does not
establish that Python loaded every file.

## D129 result

[All 35 index targets](TRANSFER_INDEX.md) preserved 18 failed
calls and two setup errors each. Shared met the criterion,
saving 10.78% against no reuse while trailing full by 0.63%.
The two half-budget selectors picked identical files in all
seven blocks, so the experiment provides no evidence of a benefit
from counting shared imports here. Shared admitted 79 files
(8.55 MiB) versus 733 (17.02 MiB) for full. The first failed call
arrived in 737 ms versus 777 ms for full and 1,045 ms for no reuse.

## D130 result

[NetworkX](TRANSFER_GRAPH.md) separated the selectors in all
seven blocks. Shared saved 3.56% versus largest-first, 8.87%
versus unrestricted reuse and 15.63% versus no reuse. It linked
225 files (12.96 MiB), paying 129 ms at the median. With identical
unrestricted reuse, robust dispatch saved 25.09% on target wall
and 13.55% including the source job versus individual hybrid.
The source and target had 2,207 and 2,244 cases respectively.

## D131 result

[The numerical panel](TRANSFER_NUMERICAL.md) grew from 1,319
to 1,531 cases. Shared saved 9.83% against no reuse and 6.10%
against full. It beat largest-first in six blocks but the median
gain was only 0.62%. The same initial byte allowance left very
different valid inventories after installation changed. Shared
linked 9.96 MiB versus 5.36 MiB for largest-first. Holding full
reuse constant, robust dispatch saved 15.67% against hybrid on
the target and 8.11% including the source job.

## D132 result

On [mixed pandas](TRANSFER_MIXED.md), all 35 targets matched
51,911 verdicts. All seven scouts matched 51,741 source verdicts.
With the same full cache and writer policy, robust placement beat
individual hybrid in every block. Median target times were 12.65 s
and 15.95 s respectively, a paired saving of 21.39%. Including the
required preceding job reduced the gain to 11.76%. Hybrid calibration
would separately cost 44.63 s if unavailable. The worker plan sums
were 6.47 ms versus 336.95 ms. The longest worker also spent less
time in test phases (6.32 s versus 8.10 s) and outside them
(5.67 s versus 7.22 s). These components can overlap across workers.

Shared beat no reuse seven times but saved just 1.86%, missing
the 5% criterion. The two half-budget policies each linked 70 files
with 68 in common in every block. Shared trailed largest-first by
0.05%. The four-panel requirement therefore failed. Keep the cache
heuristic experimental. The matched full-cache comparison tests
the whole dispatch policy, including live claims. It cannot isolate
the benefit of the two-model uncertainty rule.

## How much did uncertainty change the plan?

[Replay of the 21 passing-panel profiles](TRANSFER_DIAGNOSTIC.md)
showed the robust and single-model dispatchers chose the same
initial files, worker order and striping decision every time.
The remaining claim queues differed in 18 blocks. Any effect of
the additional cost scenario on assignments here had to come
after the initial work. The robust jobs also reduced aggregate
worker elapsed time relative to hybrid in all 21 blocks. This
rules out an explanation based solely on redistributing the same
total worker time more evenly. Worker elapsed time includes waits.

```sh
python3 -m research.shards.large.transfer_diagnostic | diff - research/shards/large/TRANSFER_DIAGNOSTIC.md
```
