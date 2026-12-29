# Can CI reach 1,000×?

[Protocol](PROTOCOL.md) · [Recorded observations](results.json) · [Tables](TABLES.md)

The strict target missed on all eight D4 transitions. Compartment reuse took
a median 3.79 s versus 9.05 s for full execution over the sequence.
The median paired speedup was 2.35×. The median ratio need not equal a
ratio of medians. The 95% column resamples the five paired blocks with
replacement and takes inverse empirical percentiles. With five observations
this spans the observed extrema. It cannot describe between-project uncertainty.

## Evaluate your own programs

Run from the repository root with Python 3.12. The command gate works with any
local executable that produces a stable verdict. Use trusted commands only.

```sh
python3 -m research.speed.challenge research/speed/example.json
```

Copy the example and specify each baseline, candidate and expected evidence.
Paths are relative to the manifest folder. Each pair runs five times in shuffled
order with a 30-minute timeout per launch. Both commands must produce the
expected exit (0 or 1), nonempty UTF-8 stdout and exact stderr (default empty).
Include stable test IDs, outcomes and relevant artifact digests in that evidence.
The timer covers subprocess launch through exit and output capture. Return code
2 means a speed miss, 1 means invalid evidence or execution error, 0 means
every paired median meets 1,000×. The example is a contract smoke test.
This script does not reset external state, infer dependencies, isolate commands
or prove semantic equivalence. Supply self-contained commands and explicit
cold, changed and failing cases. Treat reported ratios as local observations.

## Reproduce the fixed experiment

Use an isolated machine without credentials. Install Git, uv, clang, rustc and
Node. Tool versions are recorded in results.json. Preparation downloads source
and the benchmark runs third-party code. Start with a fresh build/history
directory. Avoid competing tasks. Run from the repository root.

```sh
uv venv --python 3.12.16 build/speed-env
P=build/speed-env/bin/python
uv pip install --python "$P" -r research/history/requirements.txt
"$P" -m research.history.prepare
"$P" -m research.speed.goal build/local.json
"$P" -m research.speed.report build/local.json --gate
```

The last command should exit 2 on a miss. Omit the file and flag for a
successful offline audit of the published data. The output path for new
observations must be unused. Offline checks require only standard Python.

```sh
python3 -m research.speed.report | diff - research/speed/TABLES.md
python3 -m research.speed.partition
python3 -m unittest research.speed.test_speed
```

Every block uses a fixed toolchain, environment and task definition. Inputs
are immutable regular files. Identity covers relative paths, modes and file
content within each declared component. Reuse is local to a resident process
and a single block. Live services, shared dependencies, hidden inputs, flaky
tests, filesystem races, changing tools and build artifacts violate this model.
The cache is a research instrument. No production CI tests are skipped.

## D5 · immutable inputs

[Follow-up design](SNAPSHOTS.md) · [Paired timings](SNAPSHOT_TABLE.md)

In the same prepared environment, run the following commands. Outputs require
a new file. To audit offline, pass research/speed/snapshots.json to report.

```sh
"$P" -m research.speed.snapshots build/resident.json
"$P" -m research.speed.report build/resident.json
```

The two passing repeats exceeded 1,000× under the resident input contract.
The complete sequence measured 2.35×, including initial capture. Changing the
contents behind a live snapshot is outside this experiment's assumptions.
