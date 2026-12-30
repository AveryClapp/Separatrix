# D126–127 · change bytecode writers at pytest session start

D121's single writer cut cold detection by 10.19% relative to
all workers writing. It cached fewer modules, and the second
live job took 2.54% longer. On D122 the second live job took
4.56% longer. Can we retain the first advantage without the second
cost? Freeze this test while D125 is in progress.

During interpreter startup and pytest configuration only worker
zero writes bytecode. At pytest session start, before normal file
collection, allow all workers to write. Dependencies imported late
may still incur duplicate writes. Workers collecting distinct files
can now populate the shared prefix. Check the initial flags at
the transition and verify that all finish with writes enabled.
Measure the policy in both jobs. Include transition costs inside
worker process time. No background tasks or external cache.

Repeat D121's failing index suite and D122's SciPy transfer with
fresh seven-block shuffles, seeds 5111 and 5112. Compare live
switch, live one, live all and individual hybrid all. Give each
arm a fresh empty prefix for two consecutive jobs. Retain the
original paired wall, scratch costs, profile, coverage, fixture,
claim and failure checks. Use the same source observations and
independent serial validation. Charge all source and read costs
exactly as in D121–122.

Seek at least four wins and 5% paired median first-job failed
call savings against live all on indexes, with no more than 2%
paired median regression on the second failed call. Also require
two-job wall within 2% of both live baselines on both panels.
Report the single writer and hybrid comparisons separately. These
are known suites. No claim of transfer to a hosted runner.

## Reproduce

Use [D121–122](BYTECODE.md) environments and source observations.
Measure at fresh output paths. As in D125, a partial checkpoint
resumes at the first incomplete block. The reporter consumes a
local result path or the committed archive when omitted.

```sh
for spec in 'index d33-env' 'numerical family-1.17.0'; do
  set -- $spec
  "build/$2/bin/python" -m research.shards.large.bytecode_study "$1" "build/handoff-$1.json" --handoff || exit 1
  python3 -m research.shards.large.bytecode_report "$1" "build/handoff-$1.json" --handoff
done
python3 -m research.shards.large.bytecode_report index --handoff | diff - research/shards/large/HANDOFF_INDEX.md
```

The switch arm loads a local pytest plugin. Only worker zero has
permission to write bytecode during startup. The plugin records the
interpreter flag and enables writes for each process at session
start. Session finish records the final flag and active prefix.
The parent checks both flags and the exact prefix. Bytecode file
counts include the experiment plugin when compiled. They cannot
measure duplicate writes to the same destination.

## D126–127 results

[All 56 pandas index jobs](HANDOFF_INDEX.md) reproduced 18 failed
calls and two setup errors. Switching cut first-job detection
10.28% versus live all in seven of seven blocks. Repeat detection
took 0.26% longer at the paired median. The two-job wall savings
were 1.55% versus live all and 1.30% versus live one. The much
larger 44.64% cold and 56.70% repeat detection gains against hybrid
include the effect of changing the scheduler.

[All 56 SciPy jobs](HANDOFF_NUMERICAL.md) preserved 1,531 verdicts.
Switch saved 0.87% on two jobs against live all and 4.52% against
live one. Both panels met the criterion, but improvements against
live all were small outside cold detection.

## D128 · graph transfer

Freeze a transfer to NetworkX 3.5 using the D99R and D107 wheels
and profiles. This is a known panel, new to the bytecode studies.
Use D127's exact design and threshold with seed 5113. Require
two-job wall within 2% of both live controls. Report matched
hybrid and the two live comparisons separately.

## D128 result

[All 56 graph jobs](HANDOFF_GRAPH.md) preserved 2,244 verdicts.
Switch saved 3.12% over two jobs against live all and 9.84% against
live one. Both comparisons had seven wins. Against live all, most
of the gain occurred on the first job (4.34%) and almost none on
the second (0.03%). Against live one, the repeat saved 20.09%.
The first job left a median of 1,409 bytecode files under switch
and 1,067 under one. Process timings alone cannot establish which
files accounted for the difference.

Two-job savings against hybrid all reached 31.28%. Live all alone
saved 29.03% versus hybrid all. The direct 3.12% comparison above
isolates the incremental effect of switching. All three panels met
the criterion on this host. The same local prefix served both jobs
in a pair, without remote download or cross-revision invalidation.

```sh
build/nx-3.5/bin/python -m research.shards.large.bytecode_study graph build/handoff-graph.json --handoff
python3 -m research.shards.large.bytecode_report graph --handoff | diff - research/shards/large/HANDOFF_GRAPH.md
```
