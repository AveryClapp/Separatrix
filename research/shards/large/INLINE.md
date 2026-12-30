# D25 · plan inside each pytest worker

Freeze before profiling previously unused SciPy FFT suites. D24 spent
about 1.2 seconds in a standalone collection before launching three
workers that each collected the same tests. Instead, let each worker
compute the same deterministic placement from its own collection and
the shared source timing file, then select its own shard. Account for
three planner invocations and reading and writing timing data. Reject
any disagreement in IDs, selected order or outcomes.

Use fft/tests/test_basic.py and fft/tests/test_real_transforms.py together
in the D23 environments. Follow the D23 three serial source profiles,
target oracle, version pins, thread limits and cold accounting. Retain
all upstream skips. Abort on unexpected failures. These are release
suites without a designated historical failing test.

Seven blocks shuffled with seed 2050. Compare D24 standalone collection
plus matched hybrid, inline exact-name hybrid, inline matched hybrid,
and inline matched protocol scenario. Primary comparison is standalone
versus inline matched hybrid. Secondary comparisons on the same inline
architecture isolate the D24 timing aliases and the scenario policy.
Require at least four wins and 5% lower paired median warm wall to
favor a change. Report ranges, cold wall and phase costs. Scope any
recommendation to this panel.

## Implementation and reproduction

Use the source and target environments from [D23](TRANSFER.md) and a
fresh output directory. The source command saves timings. The target
command runs an independent serial verification reference and 28 measured
jobs. Installation and the verification reference are excluded from job
wall. Per-job costs include input preparation, subprocess launch, report
I/O and validation. Inline jobs publish profile data to a local file,
which each of three processes reads in the pytest collection hook.
The parent checks all three full assignments for agreement, then checks
that the union covers each index once. Per-worker reports must match
the assigned items and expected phases in original order. This is a
local shared-filesystem experiment. Remote artifact transfer is unmeasured.

```sh
build/d23-old/bin/python -m research.shards.large.inline build/d25-local
build/d23-new/bin/python -m research.shards.large.inline build/d25-local
python3 -m research.shards.large.inline_report build/d25-local
```

## D25 aborted and D25R amendment

The unseeded run completed six blocks before an inline worker failed
TestFFT.test_dtypes_real[numpy-float32] at test_basic.py line 329.
One of 30 elements differed by 1.14054956e-07 with relative error
0.10426141 at zero absolute tolerance. The target oracle had passed.
The harness rejected the run. Its incomplete panel was never serialized
and contributes no measurements. The upstream test draws from NumPy's
global random stream, so worker assignment can change its input.

Before repeating, freeze D25R to reset the legacy NumPy random stream
at setup of each item with the unsigned CRC32 of its UTF-8 pytest ID.
Apply this to both releases and every arm, including the serial oracle.
Keep assertions, tests and tolerances unchanged. Repeat from fresh
calibration, use the same block seed and abort again on any failure.
The extra setup is timed. A pass applies only to this controlled input
stream and does not establish general order independence.

## D25R interpretation

[Controlled results](FFT.md) favor moving planning into the worker.
With identical matched hybrid assignments, warm wall dropped from
2.096 s to 1.598 s. Separate collection cost about 509 ms. The median
paired speedup was 1.313× and all seven pairs favored inline placement.
Cold wall still exceeded the single serial verification run because three
calibration runs cost 8.01 s. The serial reference was measured once.

The D24 backend rule did not recover any extra timing history. Here
the NumPy parameter moved from last to first. Removing a prefix cannot
reconstruct a trailing parameter. Only 29 of 3,227 names matched, so
this is a weak test of the value of uncertainty-aware timing. Scenario
won two pairs against matched hybrid and failed the switch criterion.

Offline verification uses the standard library.

```sh
python3 -m research.shards.large.inline_report | diff - research/shards/large/FFT.md
python3 -m unittest research.shards.test_sharding
```
