# D121–123 · how much of the scheduling result survives import reuse?

D120 reaches the first failed call in about 735 ms. D109 found
little imbalance left on the largest passing panel. Earlier jobs
suppressed bytecode writes but could read whatever the installed
environment contained. Measure process startup and repeated
collection under explicit, isolated cache states for both policies.

## Freeze before timing

Compare individual hybrid with fixture priority on D120's 12,447
pandas cases (D121), then with D105 robust live on SciPy numerical
(D122) and D108 robust live on mixed pandas (D123). No warning
cache. Use the original target wheels, workers, source observations,
serial verdicts, plan replay and coverage checks. Repeat independent
serial target validation before each study. Keep failure reporting
and setup errors on D121. Do not reuse interpreter processes.

Each shuffled block contains six consecutive-job pairs. For each
scheduler give each of three bytecode modes a new empty local
PYTHONPYCACHEPREFIX. Both jobs use that prefix. In off, no worker
writes. In one, only worker zero can write. In all, all workers
write. Workers always read normally. A single writer may avoid
redundant writes during simultaneous imports, but cannot populate
every privately claimed file. The fixture graph and robust schedule
are recomputed per job. Each robust pair uses source observation i
for block i. Use seven blocks per panel with seeds 4111–4113.

Measure wall through final validation for each job. Include planning,
history reads on every use and prior calibration once from scratch.
Show both job times and paired sums. Include first failed call and
first failure of either kind where applicable. Count cache files
and bytes after each job outside timing. Filesystem and OS page
cache are shared. These are same-release repetitions with immutable
input paths. The results cannot establish reuse after source edits
or cost of a hosted cache restore. Never share these caches across
trust boundaries. Remove each temporary cache after its pair.

Require at least four wins and 5% paired median savings for one
versus all across two jobs on every panel for a single writer
recommendation. Report each scheduler separately. Compare all to
off and the live candidate against hybrid at the same cache state.
Keep negative results. Do not pool independent programs.

## Reproduction and accounting

Use [D120](FIXTURE.md) and [D105/D108](LIVE.md) environments.
Each measurement requires a new output path. Reporters use the
committed observations if the path is omitted.

```sh
for spec in 'index d33-env' 'numerical family-1.17.0' 'mixed series-2.3.3'; do
  set -- $spec
  "build/$2/bin/python" -m research.shards.large.bytecode_study "$1" "build/bytecode-$1.json" || exit 1
  python3 -m research.shards.large.bytecode_report "$1" "build/bytecode-$1.json"
done
python3 -m research.shards.large.bytecode_report index | diff - research/shards/large/BYTECODE_INDEX.md
```

The worker reports its actual prefix and write flag at pytest
session finish. The parent checks both before retaining the write
flag in the archive. Prefixes apply to standard library, dependency,
test and harness modules. Counting files after job one may warm
filesystem metadata. Counts describe files present, not the number
of write attempts. Prefix creation, enumeration and removal are
experimental controls outside measured job wall.

The scratch column adds the original measured source jobs under
their original environments. No bytecode transfers from source to
target. Hybrid uses three protocol profiles and pays a new vector
write. Robust uses the compact summary already written by the
required recorded scout. Fixture priority uses no history.
The first and second columns isolate target execution, including
the profile read when needed. The independent serial oracle and
offline reconstruction are validation costs outside job wall.

## D121–122 results

[All 84 pandas index jobs](BYTECODE_INDEX.md) reproduced 18 failed
calls and two setup errors. With all workers writing, live scheduling
saved 37.63% on first attempted detection and 57.02% on the repeat
relative to hybrid, measured to the first failed call. In the second
job this was 286 ms versus 668 ms. Both schedulers benefited from
reuse. Against its own off control, live lost 15.04% on first
detection and saved 71.70% on repeat detection. A single writer
recovered some first-job time but saved only 0.70% on two-job wall
versus all writers. The hybrid saving was 1.84%.

[All 84 SciPy jobs](BYTECODE_NUMERICAL.md) preserved 1,531 verdicts.
All writers saved 12.65% over two live jobs versus off. A single
writer lost 5.72% against all writers on live dispatch and saved
2.56% on hybrid. With all writers, robust live saved 15.19% versus
hybrid on job one and 4.72% on job two. The warm advantage shrank
when both policies could read compiled modules. Neither panel met
the single-writer threshold.

## D123 stopped on a changed verdict

Four complete blocks ran before a live worker in the fifth block
reported a failed call in pandas 2.3.3, at
`tests/scalar/timestamp/methods/test_round.py::TestTimestampRound::test_round_sanity[round]`.
That worker also reported 16,733 passes, 343 skips and 21 expected
failures. The serial reference passed the case. The job correctly
aborted. No partial timing result qualifies for analysis. The
runner saved only the tail of pytest output, which omitted the
generated value and traceback. We cannot assign this failure to
a specific input, cache mode or scheduler. No D123 speedup is
claimed.

The item uses Hypothesis to generate nanosecond timestamps. The
NumPy item seed does not fix those examples. An exploratory call
of the installed test body on exact half steps near the limits
found disagreement between its overflow expectation and actual
rounding. D124 will check all six nontrivial granularities, both
limits and offsets −1, 0 and +1 ns from each midpoint where
representable. Compare pandas 2.3.2 and 2.3.3 with the same inputs,
record the upstream property outcome and check the rounded integer
against an independent nearest-even calculation. This is a
diagnostic, not a reconstruction of D123's missing input.

## D124 result and D125 restart

[Thirty explicit values per release](ROUNDING.md) matched the
integer nearest-even reference on both pandas versions. The upstream
property body failed on the same five ties on both versions. It
treats equality of the two distances as rounding upward for the
overflow check. At a midpoint the even neighbor can instead be
the lower one. This is a reproducible disagreement in the test
oracle. The original D123 failing example remains unknown.

D125 restarts D123 from an empty result set with the same seven
blocks, seed and threshold. In all new target workers including
the serial reference, inherit pandas' Hypothesis settings with
derandomize enabled and the example database disabled. This chooses
a deterministic stream per test function. Keep every node and every
assertion. Do not tune the stream on failure. D124 remains a separate
negative control so the explicit failing inputs stay visible.
Require the serial result to match D108. Persist each completed
block to allow interruption between blocks. Never reuse a prefix
across pairs. Record the failing node and exception detail on a
worker failure. No conclusion until the full experiment is checked.

## Reproduce D124 and D125

The first two calls produce independent observations. Compare
them in release order with the committed JSON. The reporter checks
the exact input grid and independently derives nearest-even results.

```sh
for v in 2.3.2 2.3.3; do
  "build/series-$v/bin/python" -m research.shards.large.rounding "build/rounding-$v.json"
done
python3 - <<'PY'
import json
from pathlib import Path
runs = [json.loads(Path(f"build/rounding-{v}.json").read_bytes()) for v in ("2.3.2", "2.3.3")]
assert runs == json.loads(Path("research/shards/large/rounding.json").read_bytes())
PY
python3 -m research.shards.large.rounding | diff - research/shards/large/ROUNDING.md
```

The mixed command now runs D125. D123 used the original harness
at commit e613de1. Pass a block limit of 1 to checkpoint after
the first block. Omit the limit to complete all seven, resuming
from the same path with a .partial suffix if present. Resume
reruns serial validation, checks the property manifest and
regenerates the original block order. The final report requires
all seven blocks. Keep the same wheels and machine throughout.

```sh
build/series-2.3.3/bin/python -m research.shards.large.bytecode_study mixed build/d125.json
python3 -m research.shards.large.bytecode_report mixed build/d125.json
```

## D125 result

[All 84 jobs](BYTECODE_MIXED.md) preserved 51,911 target verdicts
including the eight property items observed by the deterministic
serial reference. The first complete block was checkpointed, then
the remaining six ran after serial revalidation. No D123 timing
entered this comparison. The property manifest verifies execution
and settings. It does not record every generated value.

With all workers writing, live scheduling completed two jobs in
24.30 s versus 30.92 s for individual hybrid at the median. Paired
median savings were 21.91% cold, 20.39% on repeat and 21.14% for
the pair. Live won in every block. The second job's summed worker
planning time was 6.37 ms versus 302.82 ms. Summed process time
was 33.62 s versus 38.54 s. Prior calibration increased two-job
medians to 36.15 s and 75.55 s respectively.

Single-writer live saved 0.43% on the first job versus all writers
but lost all seven repeat jobs, with 3.56% higher paired median
wall. The first job left 824 files compared with 940 under all
writers. Single-writer hybrid saved only 0.41% over two jobs.
None of the three panels cleared the 5% single-writer threshold.
