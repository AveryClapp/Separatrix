"""D157. Replay D147 worker assignments with a single file moved."""

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from . import directory_report, transfer_report
from .bytecode_report import check_properties
from .route import positions
from .run import ROOT
from .unicode_study import FILE, RELEASES


def design():
    rng = Random(10157)
    for i in range(7):
        cells = [
            (i, side, order) for side in RELEASES for order in ("original", "front")
        ]
        rng.shuffle(cells)
        yield from cells


def references():
    source = directory_report.archive("mixed")
    data = transfer_report.verify(source, "mixed", grouped=True)
    for side in RELEASES:
        env = ROOT / "build" / ("series-" + RELEASES[side])
        ref = data[side]
        ref["root"] = env
        ref["groups"] = positions(ref["ids"])
        ref["properties"] = (
            source["rows"][0]["observed"]["oracle"]
            if side == "source"
            else source["oracle"]
        )["properties"]
    return source["rows"], data


def schedule(rows, ref, cell):
    i, side, order = cell
    row = rows[i]
    job = (
        row["observed"]["job"]
        if side == "source"
        else row["targets"]["single_compact"]["job"]
    )
    result = []
    for shard in job["shards"]:
        chosen = {}
        for index in shard:
            name = ref["ids"][index].split("::", 1)[0]
            chosen.setdefault(name, []).append(index)
        if [i for group in chosen.values() for i in group] != shard:
            raise ValueError("Noncontiguous history")
        if order == "front" and FILE in chosen:
            chosen = {FILE: chosen.pop(FILE), **chosen}
        result.append([i for group in chosen.values() for i in group])
    if sorted(i for s in result for i in s) != list(range(len(ref["ids"]))):
        raise ValueError("Coverage drift")
    return result


def run_worker(root, w, ref, shard, start):
    base = root / str(w)
    base.mkdir()
    report = base / "report.json"
    ids = ref["ids"]
    names = list(dict.fromkeys(ids[i].split("::", 1)[0] for i in shard))
    wanted = set(shard)
    env = ref["root"]
    package = env / "lib/python3.12/site-packages/pandas"
    plan = []
    collected = []
    for name in names:
        group = ref["groups"][name]
        collected.extend(ids[i] for i in group)
        plan.append(
            [str(package / name), [j for j, i in enumerate(group) if i in wanted]]
        )
    report.write_text(json.dumps(plan))
    settings = dict(
        os.environ,
        PYTHONPATH=str(ROOT),
        PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        PYTHONHASHSEED="0",
        PYTEST_ADDOPTS="",
        D22_REPORT=str(report),
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        VECLIB_MAXIMUM_THREADS="1",
        PYTHONPYCACHEPREFIX=str(root / "cache"),
    )
    settings.pop("PYTHONDONTWRITEBYTECODE", None)
    cmd = [
        env / "bin/python",
        "-m",
        "pytest",
        "-q",
        "--tb=short",
        "--disable-warnings",
        "-p",
        "no:cacheprovider",
    ]
    for plugin in ("plugin", "fft_seed", "stable_examples", "history_worker"):
        cmd.extend(("-p", "research.shards.large." + plugin))
    cmd.extend(["--rootdir", package, *[package / name for name in names]])
    began = clock()
    proc = subprocess.run(
        cmd, cwd=base, env=settings, capture_output=True, timeout=180, check=False
    )
    elapsed = clock() - began
    if proc.returncode not in (0, 1):
        raise RuntimeError(proc.stdout[-900:], proc.stderr[-300:])
    raw = json.loads(report.read_bytes())
    if raw["ids"] != collected or raw["bytecode"] != [
        settings["PYTHONPYCACHEPREFIX"],
        True,
    ]:
        raise ValueError("Worker inputs drift")
    phases = {}
    for node, p, status, xfail, _ in raw["reports"]:
        phases.setdefault(node, []).append((p, status, xfail))
    if list(phases) != [ids[i] for i in shard]:
        raise ValueError("Execution drift")
    patterns = {}
    trace = []
    for events in phases.values():
        trace.append(patterns.setdefault(tuple(events), len(patterns)))
    return {
        "process_ns": elapsed,
        "collect_ns": raw["collect_ns"],
        "properties": raw["properties"],
        "code": proc.returncode,
        "patterns": list(patterns),
        "trace": trace,
        "events": [[n, p, t - start] for n, p, t in raw["events"]],
    }


def validate(ref, shards, job):
    ids = ref["ids"]
    if len(job["runs"]) != 3 or job["shards"] != shards:
        raise ValueError("Assignment drift")
    check_properties(ids, ref["properties"], job)
    differences = []
    for w, (shard, run) in enumerate(zip(shards, job["runs"])):
        names = {ids[i].split("::", 1)[0] for i in shard}
        costs = run["collect_ns"]
        if (
            len(costs) != len(names)
            or min(costs) <= 0
            or not sum(costs) < run["process_ns"] <= job["wall_ns"]
            or len(run["trace"]) != len(shard)
            or set(run["trace"]) != set(range(len(run["patterns"])))
        ):
            raise ValueError("Invalid replay trace")
        events = []
        for pos, (i, key) in enumerate(zip(shard, run["trace"])):
            actual = run["patterns"][key]
            if [p[0] for p in actual] not in (
                ["setup", "call", "teardown"],
                ["setup", "teardown"],
            ):
                raise ValueError("Incomplete phases")
            for phase, status, xfail in actual:
                if type(xfail) is not bool or status not in (
                    "passed",
                    "failed",
                    "skipped",
                ):
                    raise ValueError("Invalid phase")
                if status == "failed":
                    events.append((ids[i], phase))
            if actual != ref["outcomes"][i]:
                differences.append((w, pos, ids[i]))
        stamps = [t for _, _, t in run["events"]]
        if (
            run["code"] != int(bool(events))
            or events != [(n, p) for n, p, _ in run["events"]]
            or stamps != sorted(stamps)
            or any(not 0 < t < job["wall_ns"] for t in stamps)
        ):
            raise ValueError("Exit or event drift")
    return differences


def measure(path):
    rows, data = references()
    for side, version in RELEASES.items():
        pins = subprocess.check_output(
            [
                data[side]["root"] / "bin/python",
                "-B",
                "-c",
                'import platform; from importlib.metadata import version; print(platform.python_version(),version("pandas"),version("pytest"))',
            ],
            text=True,
        )
        if pins.split() != ["3.12.16", version, "8.3.5"]:
            raise ValueError("Environment drift")
    with path.open("x") as out:
        for cell in design():
            ref = data[cell[1]]
            with TemporaryDirectory(dir=ROOT / "build") as tmp:
                start = clock()
                shards = schedule(rows, ref, cell)
                planned = clock() - start
                with ThreadPoolExecutor(max_workers=3) as pool:
                    tasks = [
                        pool.submit(run_worker, Path(tmp), w, ref, s, start)
                        for w, s in enumerate(shards)
                    ]
                    runs = [t.result() for t in tasks]
                job = {
                    "cell": cell,
                    "shards": shards,
                    "runs": runs,
                    "plan_ns": planned,
                    "wall_ns": clock() - start,
                }
                record = json.dumps(job, separators=(",", ":"))
                differences = validate(ref, shards, json.loads(record))
                print(record, file=out, flush=True)
                print(
                    cell, len(differences), round(job["wall_ns"] / 1e9, 2), flush=True
                )


if __name__ == "__main__":
    measure(Path(sys.argv[1]))
