"""D21. Chronological transfer with new tests and noisy parent timings."""

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from separatrix.sharding import schedule

from .replay import ROOT

FIX = "b6201eceedfc719e996dcbc3f6c17f21011fb236"
PARENT = "4a74682e0186b5f2d25906aa190cd639c705a958"
TEST = "tests/test_tenacity.py"
FAIL = TEST + "::TestWaitConditions::test_wait_falsy_callable_is_called"
METHODS = ("median", "new", "envelope")


def prepare(base):
    repo = ROOT / "build/upstream/tenacity"
    if not repo.exists():
        repo.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "git",
                "clone",
                "--no-checkout",
                "https://github.com/jd/tenacity.git",
                repo,
            ],
            check=True,
        )

    def git(*args):
        return subprocess.check_output(["git", "-C", repo, *args])

    if git("rev-parse", FIX + "^").decode().strip() != PARENT:
        raise ValueError("Parent changed")
    for version in ("profile", "bad", "fixed"):
        rev = FIX if version == "fixed" else PARENT
        files = (
            git("ls-tree", "-r", "--name-only", rev, "tenacity").decode().splitlines()
        )
        for file in [*files, TEST, "tests/__init__.py"]:
            if file.endswith(".py"):
                path = base / version / file
                path.parent.mkdir(exist_ok=True, parents=True)
                obj = FIX if version == "bad" and file.startswith("tests/") else rev
                path.write_bytes(git("show", obj + ":" + file))


def execute(folder, order=None, ids=None, collect=False):
    path = folder / ("report-" + str(order[0] if order else "all") + ".json")
    path.unlink(missing_ok=True)
    env = dict(
        os.environ,
        PYTHONPATH=os.pathsep.join(map(str, [folder, ROOT])),
        PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        PYTHONHASHSEED="0",
        PYTEST_ADDOPTS="",
        PYTHONDONTWRITEBYTECODE="1",
        REPORT=str(path),
        D21_ORDER=json.dumps(order),
        EXPECTED_MODULE=str(folder / "tenacity/__init__.py"),
    )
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
        TEST,
    ]
    if collect:
        cmd.append("--collect-only")
    start = clock()
    proc = subprocess.run(
        cmd, cwd=folder, env=env, capture_output=True, timeout=90, check=False
    )
    elapsed = clock() - start
    if proc.returncode not in (0, 1) or not path.exists():
        raise RuntimeError(proc.stdout[-900:], proc.stderr[-400:])
    raw = json.loads(path.read_text())
    nodes = raw["ids"]
    if (
        raw["invalid"]
        or not nodes
        or len(set(nodes)) != len(nodes)
        or (ids is not None and nodes != ids)
    ):
        raise ValueError("Collection drift", raw["invalid"], proc.stdout[-600:])
    if collect:
        if proc.returncode or raw["reports"]:
            raise ValueError("Unexpected collection result")
        return nodes
    selected = nodes if order is None else [nodes[i] for i in order]
    bad = folder.name == "bad" and FAIL in selected
    expect = [
        [n, p, "failed" if bad and n == FAIL and p == "call" else "passed"]
        for n in selected
        for p in ("setup", "call", "teardown")
    ]
    if [r[:3] for r in raw["reports"]] != expect or proc.returncode != int(bad):
        raise ValueError("Verdict drift", proc.stdout[-1000:])
    times = {n: 0 for n in selected}
    for n, _, _, us in raw["reports"]:
        times[n] += us
    return {"times": times, "elapsed_ns": elapsed, "failure_ns": raw.get("failure_ns")}


def plan(samples, ids, method):
    prior = samples[0]["times"]
    estimate = max if method == "envelope" else median
    costs = {n: estimate(s["times"][n] for s in samples) for n in prior}
    default = round(median(costs.values()))
    setup = median(
        round(s["elapsed_ns"] / 1000) - sum(s["times"].values()) for s in samples
    )
    result = schedule(
        [("tenacity", costs.get(n, default)) for n in ids],
        {"tenacity": setup},
        3,
        "hybrid",
    )
    if method != "median":
        for shard in result["shards"]:
            shard.sort(key=lambda i: ids[i] in prior)
    return result


def trial(folder, samples, method):
    start = clock()
    ids = execute(folder, collect=True)
    collected = clock()
    assignment = plan(samples, ids, method)
    planned = clock()
    with ThreadPoolExecutor(max_workers=3) as pool:
        runs = list(
            pool.map(lambda order: execute(folder, order, ids), assignment["shards"])
        )
    for run in runs:
        if run["failure_ns"] is not None:
            run["failure_ns"] -= start
    if sorted(n for r in runs for n in r["times"]) != sorted(ids):
        raise ValueError("Coverage drift")
    return ids, {
        "collect_ns": collected - start,
        "plan_ns": planned - collected,
        "wall_ns": clock() - start,
        "runs": runs,
        "plan": assignment,
    }


def measure():
    rng = Random(2046)
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        base = Path(tmp)
        prepare(base)
        start = clock()
        samples = []
        for _ in range(3):
            samples.append(
                execute(
                    base / "profile", ids=list(samples[0]["times"]) if samples else None
                )
            )
        data = {"samples": samples, "calibration_ns": clock() - start, "rows": []}
        for version in ("bad", "fixed"):
            for block in range(7):
                methods = list(METHODS)
                rng.shuffle(methods)
                runs = {}
                for m in methods:
                    ids, runs[m] = trial(base / version, samples, m)
                    if data.setdefault("ids", ids) != ids:
                        raise ValueError("Changed IDs")
                data["rows"].append({"version": version, "runs": runs})
                print(version, block, flush=True)
        return data


if __name__ == "__main__":
    result = measure()
    with Path(sys.argv[1]).open("x") as out:
        json.dump(result, out, separators=(",", ":"))
        out.write("\n")
