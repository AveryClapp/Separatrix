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
