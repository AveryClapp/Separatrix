"""D23. Transfer source observations to target items without target fitting."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from separatrix.sharding import schedule

from .run import FILES, ROOT, execute, scenario

SOURCE = {"numpy": "2.2.5", "scipy": "1.15.2"}
TARGET = {"numpy": "2.3.1", "scipy": "1.16.0"}
METHODS = ["hybrid", "protocol"]


def calibrate(base, project):
    start = clock()
    first = execute(base, project, protocol=True)
    ref = {"ids": first.pop("ids"), "outcomes": first.pop("outcomes")}
    samples = [
        first,
        *(execute(base, project, reference=ref, protocol=True) for _ in range(2)),
    ]
    return {**ref, "samples": samples, "calibration_ns": clock() - start}


def assign(source, ids, method):
    samples = source["samples"]
    vectors = []
    for s in samples:
        times = s["protocol_us" if method == "protocol" else "us"]
        lookup = dict(zip(source["ids"], times))
        default = round(median(times))
        vectors.append([lookup.get(node, default) for node in ids])
    if method == "protocol":
        return scenario(vectors, 3)
    setup = median(round(s["process_ns"] / 1000) - sum(s["us"]) for s in samples)
    tasks = [("suite", median(v)) for v in zip(*vectors)]
    return schedule(tasks, {"suite": setup}, 3, "hybrid")["shards"]


def trial(base, project, source, ref, method, planner=assign):
    start = clock()
    ids = execute(base, project, reference=ref, collect=True)
    collected = clock()
    shards = planner(source, ids, method)
    planned = clock()
    if sorted(i for s in shards for i in s) != list(range(len(ids))):
        raise ValueError("Incomplete plan")
    with ThreadPoolExecutor(max_workers=3) as pool:
        runs = list(pool.map(lambda s: execute(base, project, s, ref), shards))
    return {
        "collect_ns": collected - start,
        "plan_ns": planned - collected,
        "shards": shards,
        "runs": runs,
        "wall_ns": clock() - start,
    }


def measure(base, project, source, rng):
    start = clock()
    oracle = execute(base, project)
    elapsed = clock() - start
    ref = {"ids": oracle.pop("ids"), "outcomes": oracle.pop("outcomes")}
    print(project, len(ref["ids"]), elapsed / 1e9, flush=True)
    rows = []
    for i in range(7):
        methods = METHODS.copy()
        rng.shuffle(methods)
        rows.append({m: trial(base, project, source, ref, m) for m in methods})
        print(project, i, flush=True)
    return {**ref, "oracle": oracle, "oracle_ns": elapsed, "rows": rows}


def main(folder):
    packages = {p: version(p) for p in FILES}
    if packages not in (SOURCE, TARGET):
        raise ValueError(packages)
    folder.mkdir(exist_ok=True)
    rng = Random(2048)
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        for project in FILES:
            path = folder / f"{project}-source.json"
            if packages == SOURCE:
                result = calibrate(Path(tmp), project)
                print(
                    project,
                    len(result["ids"]),
                    result["calibration_ns"] / 1e9,
                    flush=True,
                )
            else:
                result = measure(Path(tmp), project, json.loads(path.read_text()), rng)
                path = folder / f"{project}-target.json"
            with path.open("x") as out:
                json.dump({"packages": packages, **result}, out, separators=(",", ":"))
                out.write("\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
