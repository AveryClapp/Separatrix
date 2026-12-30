"""Learn reusable residue sums from one fully checked scout job."""

import json
import sys
from functools import partial
from importlib.metadata import version
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from . import frame, scout, stream, stripe
from .replica import run_job
from .residual import SCI, SCI_NEW
from .route import positions, routed_trial
from .run import FRESH_PANEL, GRAPH_PANEL, NUMERICAL_PANEL, ROOT, STRESS_PANEL

OLD = {**frame.SOURCE, "python-dateutil": "2.9.0.post0"}
NEW = {**frame.TARGET, "python-dateutil": "2.9.0.post0"}
STUDIES = {
    "index": (FRESH_PANEL, OLD, NEW, 2118),
    "numerical": (NUMERICAL_PANEL, SCI, SCI_NEW, 2119),
    "pooled": (STRESS_PANEL, OLD, NEW, 2120),
    "graph": (
        GRAPH_PANEL,
        {**SCI, "networkx": "3.4.2"},
        {**SCI, "networkx": "3.5"},
        2121,
    ),
}
METHODS = ["median", "lpt", "adaptive", "scout", "fixed", "learned"]


def summary(ids, panel, job):
    groups = positions(ids)
    features = job["features"]
    files = stream.order(panel, features, "scout")
    rule = (scout.RATES["scout"], sum(v[0] for v in features.values()))
    collection = {f: [] for f in groups}
    times = [None] * len(ids)
    for w, (shard, run) in enumerate(zip(job["shards"], job["runs"])):
        claimed = [files[3 + i] for i in run["claims"]]
        owned, _ = scout.ownership(files, groups, rule, run, w, claimed)
        if (
            len(owned) != len(run["collect_ns"])
            or len(shard) != len(run["protocol_us"])
            or len(shard) != len(run["us"])
        ):
            raise ValueError("Incomplete telemetry")
        for f, ns in zip(owned, run["collect_ns"]):
            collection[f].append(ns)
        for i, t, phase in zip(shard, run["protocol_us"], run["us"]):
            if times[i] is not None or type(t) is not int or t < 0 or t + 2 < phase:
                raise ValueError("Invalid protocol time")
            times[i] = t
    if None in times or not all(collection.values()):
        raise ValueError("Missing telemetry")
    result = {}
    for f, g in groups.items():
        sums = [
            sum(times[i] for i in g[k::width]) for width in (2, 3) for k in range(width)
        ]
        result[f] = [len(g), round(median(collection[f]) / 1000), *sums]
    return result


def encode(profile):
    return json.dumps(profile, separators=(",", ":")).encode()


def source(base, folder, panel, seed):
    data = frame.measure(base, None, panel=panel)
    ref = {k: data[k] for k in ("ids", "outcomes")}
    rows = []
    rng = Random(seed + 100)
    for i in range(7):
        order = ["plain", "record"]
        rng.shuffle(order)
        row = {}
        for m in order:
            start = clock()
            job = stream.trial(base, ref, "scout", panel, protocol=m == "record")
            if m == "record":
                profile = summary(ref["ids"], panel, job)
                (
                    folder / "summary.json" if i == 0 else base / "sample.json"
                ).write_bytes(encode(profile))
            row[m] = {"job": job, "wall_ns": clock() - start}
        rows.append(row)
        print("source", i, flush=True)
    data["telemetry"] = rows
    return data


def placement(profile, method):
    if method not in ("fixed", "learned") or len(profile) < 3:
        raise ValueError("Invalid learned policy")
    costs = {}
    counts = {}
    setup = {}
    for f, row in profile.items():
        if (
            len(row) != 7
            or any(type(x) is not int or x < 0 for x in row)
            or row[0] == 0
            or sum(row[2:4]) != sum(row[4:])
        ):
            raise ValueError("Invalid residue sums")
        n, observed = row[:2]
        counts[f] = n
        setup[f] = (50 * n, min(500 * n, observed) if method == "learned" else 50 * n)
        costs[f] = tuple(sum(row[2:4]) + c for c in setup[f])

    def stripes(f, width):
        row = profile[f]
        sums = ([sum(row[2:4])], row[2:4], row[4:])[width - 1]
        return {w: tuple(t + c for c in setup[f]) for w, t in enumerate(sums)}

    return stripe.choose(costs, counts, stripes, (1, 2, 3))


def target(base, folder, panel, seed):
    # Prepare independent baseline files without loading other methods' evidence
    # into their measured reads.
    prior = json.loads((folder / "source.json").read_bytes())
    profiles = frame.rebuild(prior)
    first = prior["jobs"][0]
    inputs = {
        "all": profiles,
        "one": [{"ids": profiles["ids"], "samples": profiles["samples"][:1]}, first],
    }
    costs = {}
    loaded = {}
    for name, value in inputs.items():
        path = base / (name + ".json")
        start = clock()
        path.write_bytes(encode(value))
        saved = clock()
        loaded[name] = json.loads(path.read_bytes())
        costs[name] = [saved - start, clock() - saved]
    start = clock()
    compact = json.loads((folder / "summary.json").read_bytes())
    costs["compact"] = [0, clock() - start]
    if (
        list(compact) != list(positions(prior["ids"]))
        or set(compact) != set(panel[1])
        or compact
        != summary(prior["ids"], panel, prior["telemetry"][0]["record"]["job"])
    ):
        raise ValueError("Summary drift")
    start = clock()
    oracle = frame.execute(base, panel)
    elapsed = clock() - start
    ref = {k: oracle.pop(k) for k in ("ids", "outcomes")}
    rng = Random(seed)
    rows = []
    for i in range(7):
        order = METHODS.copy()
        rng.shuffle(order)
        row = {}
        for method in order:
            if method == "scout":
                job = stream.trial(base, ref, method, panel)
            elif method == "adaptive":
                one, job0 = loaded["one"]
                job = routed_trial(
                    base,
                    one,
                    ref,
                    "static",
                    panel=panel,
                    router=partial(stripe.placement, jobs=[job0], method=method),
                )
            elif method in ("fixed", "learned"):
                job = routed_trial(
                    base,
                    compact,
                    ref,
                    "static",
                    panel=panel,
                    router=partial(placement, method=method),
                )
            else:
                job = run_job(base, loaded["all"], ref, method, panel)
            row[method] = job
        rows.append(row)
        print("target", i, flush=True)
    return {**ref, "oracle": oracle, "oracle_ns": elapsed, "costs": costs, "rows": rows}


def main(folder, project):
    panel, old, new, seed = STUDIES[project]
    packages = {p: version(p) for p in old}
    if packages not in (old, new):
        raise ValueError("Package drift")
    folder.mkdir(exist_ok=True)
    first = packages == old
    path = folder / ("source.json" if first else "target.json")
    if path.exists() or (first and (folder / "summary.json").exists()):
        raise FileExistsError(path)
    with TemporaryDirectory(dir=ROOT / "build") as temp:
        run = source if first else target
        data = run(Path(temp), folder, panel, seed)
    with path.open("x") as out:
        json.dump({"packages": packages, **data}, out, separators=(",", ":"))


if __name__ == "__main__":
    main(Path(sys.argv[2]), sys.argv[1])
