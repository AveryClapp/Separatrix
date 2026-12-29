# D3 · historical time to first failure

[Protocol](PROTOCOL.md) · [Pinned commit triples](cases.json) · [Findings](RESULTS.md) · [Measurements](results.json) · [Tables](TABLES.md)

This is a research adapter for existing pytest suites. It imports the
Separatrix edge metric without changing the LLVM CLI or GitHub Action.
The target is the affected component's tests, not the entire repository.
No upstream code or dependencies are vendored.

## Replay from the repository root

Use a disposable environment without credentials. The experiment downloads
and executes pinned upstream code. Use Git and uv with CPython 3.12.16.
The first step creates an isolated environment under the ignored build tree.

```sh
uv venv --python 3.12.16 build/history-env
PY=build/history-env/bin/python
uv pip install --python "$PY" -r research/history/requirements.txt
"$PY" -m research.history.prepare
"$PY" -m unittest research.history.test_order
"$PY" -m research.history.replay
"$PY" -m research.history.benchmark
"$PY" -m research.history.tables > research/history/TABLES.md
"$PY" -m research.history.robustness
```

Preparation uses Git archives of pinned Python module paths and the same
test bytes on every revision within a case. Humanize's generated version
metadata is represented by a constant in the scratch directory. Click uses
its upstream runner fixture. attrs loads its original test helpers. The
Packaging adapter removes the two Cartesian methods by AST location and
appends the two named regression tests and their import. Source versions
are loaded directly from the per-revision src directory. The pytest plugin
checks the resolved production module path on every run.

The benchmark repeats validation and writes a new results.json after all
cases pass. To regenerate tables from the published data alone, run only
the tables module using Python 3.12. Timing will vary across machines.
Avoid competing jobs while benchmarking. No hosted workflow automatically
executes historical third-party code.

## Reading raw records

Each case includes the affected methods, number of tests that reach them,
trace size, standalone profiling cost, all failing test names, and a list
of observations in execution order. Each observation gives its block,
ordering policy, seed, zero-based original index of the first failure,
one-based rank, and three times in nanoseconds. The monotonic timestamps
share a clock across the parent and child processes on the measurement host.

Warm wall time includes Python startup, collection, ordering and failure
rendering through the first failed call report. Loop time begins at first
setup. Ordering includes policy import, cache reads and static AST comparison
where required. Cold estimates add one measured baseline run and relevant
cache construction to warm medians. They exclude environment preparation,
network transfer and source checkout. The shortest-first policy uses a
single previous untraced run's call durations. The reported failed ranks
come from actual execution with pytest -x. The runner rejects changes to
the expected first failed test for that permutation.
