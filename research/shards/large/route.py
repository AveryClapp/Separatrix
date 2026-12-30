"""D28. Assign files before collection and split within each replica set."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from itertools import product
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from separatrix.sharding import schedule

from .backend import extended_ids
from .inline import inline_trial
from .reuse import reconstruct
from .reuse_report import recorded
from .run import NDIMAGE_PANEL, ROOT, execute, scenario

TARGET = {"numpy": "2.3.1", "scipy": "1.16.2"}
METHODS = ["cyclic", "median", "routed", "robust"]
FILES = NDIMAGE_PANEL[1]
STATIC = {FILES[0]: [0, 1], FILES[1]: [2], FILES[2]: [2]}


def positions(ids):
    groups = {}
    for i, node in enumerate(ids):
        groups.setdefault(node.split("::", 1)[0], []).append(i)
    return groups


def route(source):
    groups = positions(source["ids"])
    if set(groups) != set(FILES):
        raise ValueError("Source file drift")
    counts = [len(groups[f]) for f in FILES]
    costs = [
        [sum(s["us"][i] + 50 for i in groups[f]) for f in FILES]
        for s in source["samples"]
    ]

    def key(masks):
        sizes = [sum(bool(m & bit) for bit in (1, 2, 4)) for m in masks]
        # Scale by six so division among one, two or three replicas is exact.
        peak = max(
            sum(
                6 * c[j] // sizes[j] + 300 * counts[j]
                for j, m in enumerate(masks)
                if m & bit
            )
            for c in costs
            for bit in (1, 2, 4)
        )
        return peak, sum(n * k for n, k in zip(counts, sizes)), masks

    masks = min(
        (m for m in product(range(1, 8), repeat=3) if m[0] | m[1] | m[2] == 7), key=key
    )
    return {f: [w for w in range(3) if m & (1 << w)] for f, m in zip(FILES, masks)}


def local_plan(source, ids, method, routes):
    """Return assignments in local collection coordinates for visible files."""
    if method == "joint":
        shards = [[], [], []]
        for f, indices in positions(ids).items():
            workers = routes[f]
            new = 0
            for i in indices:
                if len(workers) == 1:
                    w = workers[0]
                elif ids[i] in source:
                    w = source[ids[i]]
                    if w not in workers:
                        raise ValueError("Invalid owner")
                else:
                    w = workers[new % len(workers)]
                    new += 1
                shards[w].append(i)
        return [sorted(s) for s in shards]
    if method == "static":
        shards = [[], [], []]
        for f, indices in positions(ids).items():
            workers = routes[f]
            for i, j in enumerate(indices):
                shards[workers[i % len(workers)]].append(j)
        return [sorted(s) for s in shards]
    dispatch = 0 if method in ("protocol_beam", "point") else 50
    mapped = extended_ids(source["ids"], ids)
    vectors = []
    for sample in source["samples"]:
        lookup = dict(zip(source["ids"], sample["us"]))
        default = round(median(sample["us"]))
        vectors.append([lookup.get(n, default) + dispatch for n in mapped])
    shards = [[], [], []]
    for f, indices in positions(ids).items():
        workers = routes[f]
        times = [[v[i] for i in indices] for v in vectors]
        if method in ("robust", "protocol_beam"):
            parts = scenario(times, len(workers))
        else:
            tasks = [("file", median(x)) for x in zip(*times)]
            parts = schedule(tasks, {"file": 0}, len(workers), "hybrid")["shards"]
        for w, part in zip(workers, parts):
            shards[w].extend(indices[j] for j in part)
    return [sorted(s) for s in shards]


def merge(ids, routes, results):
    """Reconcile replicas in global coordinates and enforce exact coverage."""
    agreed = {}
    groups = positions(ids)
    for w, (indices, r) in enumerate(results):
        plans = r.pop("shards")
        if len(plans) != 3 or sorted(i for shard in plans for i in shard) != list(
            range(len(indices))
        ):
            raise ValueError("Bad local plan")
        for owner, shard in enumerate(plans):
            for i in shard:
                j = indices[i]
                workers = routes[ids[j].split("::", 1)[0]]
                if (
                    w not in workers
                    or owner not in workers
                    or agreed.setdefault(j, owner) != owner
                ):
                    raise ValueError("Replica disagreement")
        if indices != sorted(i for f, g in groups.items() if w in routes[f] for i in g):
            raise ValueError("Incomplete replica")
    if len(agreed) != len(ids) or len(results) != 3:
        raise ValueError("Missing coverage")
    return [[i for i in range(len(ids)) if agreed[i] == w] for w in range(3)]


def routed_trial(
    base,
    source,
    ref,
    method,
    *,
    panel=NDIMAGE_PANEL,
    router=None,
    priority=None,
    feedback=False,
    protocol=False,
    natural_registration=False,
):
    start = clock()
    routes = (
        router(source) if router else STATIC if method == "static" else route(source)
    )
    if method == "joint":
        routes, source = routes
    planned = clock()
    path = base / "profiles.json"
    if method != "static":
        path.write_text(json.dumps(source))
    groups = positions(ref["ids"])
    published = clock()

    def worker(w):
        files = [f for f in panel[1] if w in routes[f]]
        indices = [i for f in files for i in groups[f]]
        subset = {k: [v[i] for i in indices] for k, v in ref.items()}
        run = execute(
            base,
            panel,
            reference=subset,
            files_subset=files,
            protocol=protocol,
            feedback_start=start if feedback else None,
            inline={
                "priority": priority,
                "source": None if method == "static" else str(path),
                "worker": w,
                "method": method,
                "routes": routes,
                "natural_registration": natural_registration,
            },
        )
        return indices, run

    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(worker, range(3)))
    shards = merge(ref["ids"], routes, results)
    return {
        "routes": routes,
        "route_ns": planned - start,
        "publish_ns": published - start,
        "shards": shards,
        "runs": [r for _, r in results],
        "wall_ns": clock() - start,
    }


def measure(base):
    if any(version(p) != v for p, v in TARGET.items()):
        raise ValueError("Target drift")
    start = clock()
    prior = recorded()
    loaded = clock()
    source = reconstruct(prior)
    rebuilt = clock()
    oracle = execute(base, NDIMAGE_PANEL)
    elapsed = clock() - rebuilt
    ref = {"ids": oracle.pop("ids"), "outcomes": oracle.pop("outcomes")}
    rows = []
    rng = Random(2053)
    for i in range(7):
        methods = METHODS.copy()
        rng.shuffle(methods)
        row = {}
        for m in methods:
            row[m] = (
                routed_trial(base, source, ref, m)
                if m in ("routed", "robust")
                else inline_trial(base, source, ref, m, NDIMAGE_PANEL)
            )
        rows.append(row)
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
