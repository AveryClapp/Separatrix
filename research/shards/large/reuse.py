"""D27. Recover timing observations from complete cyclic jobs."""

import json
import sys
from importlib.metadata import version
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from separatrix.sharding import schedule

from .backend import extended_ids
from .inline import inline_trial
from .ndimage_report import archive
from .run import NDIMAGE_PANEL, ROOT, execute, scenario

METHODS = ["cyclic", "first", "median", "scenarios"]
TARGET = {"numpy": "2.3.1", "scipy": "1.16.1"}


def reconstruct(target):
    """Reassemble times by original item index rather than process order."""
    ids = target["ids"]
    samples = []
    for row in target["rows"][:3]:
        job = row["cyclic"]
        times = [None] * len(ids)
        if (
            job["shards"] != [list(range(w, len(ids), 3)) for w in range(3)]
            or len(job["runs"]) != 3
        ):
            raise ValueError("Not cyclic")
        for shard, run in zip(job["shards"], job["runs"]):
            if len(shard) != len(run["us"]):
                raise ValueError("Missing timing")
            for i, t in zip(shard, run["us"]):
                times[i] = t
        if any(type(t) is not int or t < 0 for t in times):
            raise ValueError("Invalid duration")
        samples.append({"us": times})
    if len(samples) != 3:
        raise ValueError("Missing history")
    return {"ids": ids, "samples": samples}


def place(source, ids, method):
    mapped = extended_ids(source["ids"], ids)
    vectors = []
    for s in source["samples"][: 1 if method == "first" else 3]:
        costs = dict(zip(source["ids"], s["us"]))
        default = round(median(s["us"]))
        vectors.append([costs.get(n, default) for n in mapped])
    if method == "scenarios":
        return scenario(vectors, 3)
    tasks = [("suite", median(v)) for v in zip(*vectors)]
    return schedule(tasks, {"suite": 0}, 3, "hybrid")["shards"]


def measure(base):
    if any(version(p) != v for p, v in TARGET.items()):
        raise ValueError("Target drift")
    start = clock()
    prior = archive()["target"]
    loaded = clock()
    source = reconstruct(prior)
    rebuilt = clock()
    first = {"ids": source["ids"], "samples": source["samples"][:1]}
    oracle_start = clock()
    oracle = execute(base, NDIMAGE_PANEL)
    elapsed = clock() - oracle_start
    ref = {"ids": oracle.pop("ids"), "outcomes": oracle.pop("outcomes")}
    rows = []
    rng = Random(2052)
    for i in range(7):
        methods = METHODS.copy()
        rng.shuffle(methods)
        rows.append(
            {
                m: inline_trial(
                    base, first if m == "first" else source, ref, m, NDIMAGE_PANEL
                )
                for m in methods
            }
        )
        print(i, flush=True)
    return {
        **ref,
        "packages": TARGET,
        "load_ns": loaded - start,
        "rebuild_ns": rebuilt - loaded,
        "oracle": oracle,
        "oracle_ns": elapsed,
        "rows": rows,
    }


if __name__ == "__main__":
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        data = measure(Path(tmp))
    with Path(sys.argv[1]).open("x") as out:
        json.dump(data, out, separators=(",", ":"))
        out.write("\n")
