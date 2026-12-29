"""D17. Measure a complete sharded job, retaining every failing call."""

import json
import os
import platform
import subprocess
import sys
from bisect import bisect_right
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from research.history.prepare import CASES, ROOT, WORK
from research.history.prepare import HERE as HISTORY
from separatrix.sharding import POLICIES, schedule


def launch(directory, name, version, chunks, suites=CASES, ends=None):
    base = WORK / name / version
    report = directory / (name + "-" + str(chunks[0]) + ".json")
    report.unlink(missing_ok=True)
    env = dict(
        os.environ,
        PARTS=str(parts(name)),
        PYTHONPATH=os.pathsep.join(map(str, [base / "src", ROOT])),
        PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        PYTHONDONTWRITEBYTECODE="1",
        PYTEST_ADDOPTS="",
        PYTHONHASHSEED="0",
        TZ="UTC",
        CHUNKS=json.dumps(chunks),
        EXPECTED_MODULE=str((base / "src" / suites[name]["module"]).resolve()),
        REPORT=str(report),
    )
    if ends is not None:
        env["D19_ENDS"] = json.dumps(ends)
    else:
        env.pop("D19_ENDS", None)
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "-p",
        "research.shards.plugin",
        "-p",
        "no:cacheprovider",
        "-q",
        "--tb=short",
        "--disable-warnings",
        suites[name]["test"],
    ]
    start = clock()
    proc = subprocess.run(
        cmd, cwd=base, env=env, capture_output=True, timeout=90, check=False
    )
    elapsed = clock() - start
    if proc.returncode not in (0, 1) or not report.exists():
        raise RuntimeError((name, proc.stdout[-400:], proc.stderr[-400:]))
    return name, chunks, elapsed, proc.returncode, report


def parts(name):
    return 9 if name == "more" else 3


def verify(raw, ids, failures, ends=None, items=False):
    name, chunks, elapsed, code, path = raw
    data = json.loads(path.read_text())
    if data["invalid"] or data["ids"] != ids or len(ids) != len(set(ids)):
        raise ValueError(f"{name} module or test drift")

    def chunk(i):
        return (
            bisect_right(ends, i) if ends is not None else parts(name) * i // len(ids)
        )

    expected, costs = [], [0] * (len(ends) if ends else parts(name))
    for i, node in enumerate(ids):
        if chunk(i) in chunks:
            expected.extend(
                [
                    [
                        node,
                        phase,
                        "failed" if node in failures and phase == "call" else "passed",
                    ]
                    for phase in ("setup", "call", "teardown")
                ]
            )
    if [r[:3] for r in data["reports"]] != expected or code != int(
        any(r[2] == "failed" for r in expected)
    ):
        raise ValueError(f"{name} verdict mismatch")
    index = {node: i for i, node in enumerate(ids)}
    times = [0] * len(ids) if items else None
    for node, _, _, value in data["reports"]:
        costs[chunk(index[node])] += value
        if items:
            times[index[node]] += value
    record = {
        "name": name,
        "chunks": chunks,
        "wall_ns": elapsed,
        "costs_us": costs,
        "calls": len(expected) // 3,
        "failures": [r[0] for r in expected if r[2] == "failed"],
    }

    if items:
        record["items_us"] = times
    return record


def profile(directory, cases, suites=CASES, items=False):
    ids, samples, setup, tasks = {}, {}, {}, []
    for name in suites:
        runs = samples[name] = []
        for _ in range(3):
            raw = launch(directory, name, "good", list(range(parts(name))), suites)
            nodes = ids.setdefault(name, json.loads(raw[-1].read_text())["ids"])
            if name in cases and (
                len(nodes) != cases[name]["tests"]
                or not set(cases[name]["failures"]) <= set(nodes)
            ):
                raise ValueError("D3 suite changed")
            runs.append(verify(raw, nodes, [], items=items))
        setup[name] = median(
            round(r["wall_ns"] / 1000) - sum(r["costs_us"]) for r in runs
        )
        tasks.extend(
            (name, median(r["costs_us"][i] for r in runs)) for i in range(parts(name))
        )
    return ids, samples, {"tasks": tasks, "setup": setup, "workers": 3}


def trial(directory, spec, version, policy, ids, cases, suites=CASES, ends=None):
    def worker(indices):
        start = clock()
        results = []
        offset = 0
        for name in suites:
            chunks = [i - offset for i in indices if spec["tasks"][i][0] == name]
            offset += len(ends[name]) if ends else parts(name)
            if chunks:
                results.append(
                    launch(
                        directory,
                        name,
                        version,
                        chunks,
                        suites,
                        ends[name] if ends else None,
                    )
                )
        return clock() - start, results

    start = clock()
    plan = schedule(**spec, policy=policy)
    planned = clock()
    with ThreadPoolExecutor(max_workers=3) as pool:
        workers = list(pool.map(worker, plan["shards"]))
    wall = clock() - start
    if sorted(i for shard in plan["shards"] for i in shard) != list(
        range(len(spec["tasks"]))
    ):
        raise ValueError("Not a permutation")
    reports = []
    for duration, raws in workers:
        runs = [
            verify(
                r,
                ids[r[0]],
                cases[r[0]]["failures"] if version == "bad" else [],
                ends[r[0]] if ends else None,
                items=bool(ends),
            )
            for r in raws
        ]
        reports.append({"elapsed_ns": duration, "runs": runs})
    return {
        "plan": plan,
        "plan_ns": planned - start,
        "wall_ns": wall,
        "workers": reports,
    }


def measure():
    rng = Random(2042)
    cases = json.loads((HISTORY / "results.json").read_text())["cases"]
    rows = []
    with TemporaryDirectory(dir=WORK) as tmp:
        directory = Path(tmp)
        ids, samples, spec = profile(directory, cases)
        for version in ("bad", "fixed"):
            for block in range(7):
                policies = list(POLICIES)
                rng.shuffle(policies)
                runs = {
                    p: trial(directory, spec, version, p, ids, cases) for p in policies
                }
                rows.append({"version": version, "block": block, "runs": runs})
                print(version, block, flush=True)
    return {
        "python": platform.python_version(),
        "system": platform.system(),
        "machine": platform.machine(),
        "samples": samples,
        "spec": spec,
        "rows": rows,
    }


if __name__ == "__main__":
    data = measure()
    with Path(sys.argv[1]).open("x") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
