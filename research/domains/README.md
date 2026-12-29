# D6 · deterministic command reuse under projected edits

[Plan](PROTOCOL.md) · [Timing and model tables](TABLES.md) · [Raw records](results.json)

## Use the experimental accelerator

```python
from separatrix.accelerate import Accelerator, Filter

cache = Accelerator()
task = Filter(("sort", "-n"), b"42\n1\n", "fixed-image-and-locale-v1")
(exit_code, stdout, stderr), hit = cache.run("numeric-sort", task)
assert exit_code == 0 and stdout == b"1\n42\n" and not hit
assert cache.run("numeric-sort", task)[1]
```

Use trusted, deterministic, side-effect-free commands whose entire input is
argv and stdin. Run in one fixed environment. Change the context whenever
tools, runtime, environment, locale or other dependencies change. If you
cannot enumerate these dependencies, run the command normally. Each slot
keeps one successful input and output in memory until replaced. There is no
eviction across slots. No file artifacts are recreated. A hit requires
matching context, command, digest and exact input bytes. The mathematical
model never overrides those checks.

## Reproduce

The offline report and tests use only Python 3.12 from the repository root.
To reconstruct path masks, first run the D4 setup and ensure each build/upstream
clone contains the commit in tips.json. No external code runs in the offline report.

```sh
python3 -m research.domains.report | diff - research/domains/TABLES.md
python3 -m unittest research.domains.test_domains
python3 -m research.domains.traces | diff - research/domains/traces.json
```

The measurement host ran Darwin arm64, CPython 3.12.16. Install the programs
listed in [tool versions](tools.txt). Run on an idle host using a new output
path. Platform differences can affect command behavior and timing.

```sh
build/speed-env/bin/python -m research.domains.run build/commands.json
build/speed-env/bin/python -m research.domains.report build/commands.json
```

Each mask bit selects the corresponding path in traces.json. Git history uses
first-parent diffs with renames treated as delete/add. The final repeat is
index −2 and the cold start is −1. All fixture construction is outside the
timed interval. Each record retains timings in ns, launched commands by slot
and SHA-256 digests of the common stdout. All exits were zero and stderr empty.
The report checks changed outputs, masks, schedules and repeated digests.

The second table divides modeled work by best contiguous held-out work.
Lower is better. A charge is a hypothetical fixed fee per group per dispatch.
Layout bits measure the entropy of a Boltzmann distribution over all 2,048
training layouts at a 1 ms temperature. This last diagnostic is exploratory.
The layout comparison uses all held-out masks including empty ones. It is
separate from the measured independent-slot accelerator.

## D7 · optional planning

[Live experiment](LIVE.md) · [Paired block totals](LIVE_TABLE.md)

Use per-command reuse by default. Group only when the cache backend really
charges per group. Estimate the fee separately from unavoidable per-byte work.
The optional planner uses observed edit masks, task times and fees in the
same units. Its temperature affects only the layout entropy diagnostic.

```python
from separatrix.accelerate import Batch, Filter
from separatrix.compartments import plan

layout = plan([0b011, 0b100, 0b011], costs=[3, 5, 6], fee=1)
worker = Batch(layout.ends)
tasks = [Filter(("sort", "-n"), x, "fixed-v1") for x in (b"2\n", b"1\n", b"3\n")]
verdicts, executed_indices = worker.run(tasks)
assert worker.run(tasks)[1] == []
```

Run `python3 -m research.domains.live_report` to audit the archived timings.
In the original environment, `build/speed-env/bin/python -m research.domains.live build/layouts.json`
replays them against D6 output digests. A toolchain changing any emitted bytes
will fail the replay. D7 used the illustrative 1 ms fee only in prediction.
Both grouped policies lost to individual caching in all four projections.
