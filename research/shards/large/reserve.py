"""D52–53. Give each worker private files and a common queue of elastic work."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter_ns as clock

from .dispatch import partition, replay
from .family import SCI, SCI_NEW, SCI_OLD
from .joint import PANEL as NUMPY
from .joint import TARGET as NP_OLD
from .joint import first
from .pool import placement
from .queue_trial import job as baseline
from .queue_trial import main
from .replica import METHODS as CONTROLS
from .replica import positions, routed_trial
from .run import execute

NP_NEW = {**NP_OLD, "numpy": "2.3.3"}
METHODS = [*CONTROLS, "joint_one", "novelty", "fixed", "reserve_one", "reserve"]


def reserve(source):
    groups = positions(source["ids"])
    samples = source["samples"]
    if len(groups) < 4 or not samples:
        raise ValueError("Need at least four files and one profile")

    def score(f):
        indices = groups[f]
        times = [[s["us"][i] for i in indices] for s in samples]
        return min(sum(v) - max(v) for v in times) - 100 * len(indices)

    shared = max(groups, key=score)
    rest = [i for f, g in groups.items() if f != shared for i in g]
    routes = placement(
        {
            "ids": [source["ids"][i] for i in rest],
            "samples": [{"us": [s["us"][i] for i in rest]} for s in samples],
        }
    )
    routes[shared] = [0, 1, 2]
    return routes


def routing(source, method):
    return reserve(first(source) if method == "reserve_one" else source)


def shared_file(routes):
    (shared,) = [f for f, workers in routes.items() if len(workers) > 1]
    return shared


def reconstruct(source, ids, job, *, method, priority=None):
    routes = routing(source, method)
    if routes != job["routes"] or not 0 < job["route_ns"] < job["publish_ns"]:
        raise ValueError("Reserve route drift")
    return replay_partial(first(source), ids, job, routes, priority)


def replay_partial(profile, ids, job, routes, priority=None):
    shared = [f for f, workers in routes.items() if len(workers) > 1]
    private, plan = partition(profile, ids, shared)
    if priority:
        private.sort(key=lambda i: priority not in ids[i])
    shards = replay(plan, job["trace"], job["runs"])
    return [
        [i for i in private if routes[ids[i].split("::", 1)[0]] == [w]] + part
        for w, part in enumerate(shards)
    ]


def job(base, source, ref, method, panel, *, feedback=False, priority=None):
    if method == "fixed":
        return routed_trial(base, source, ref, "static", panel=panel, router=reserve)
    if method not in ("reserve_one", "reserve"):
        return baseline(base, source, ref, method, panel)
    return partial_trial(
        base,
        ref,
        method,
        panel,
        lambda: routing(source, method),
        source,
        feedback=feedback,
        priority=priority,
    )


def partial_trial(
    base, ref, method, panel, router, source=None, *, feedback=False, priority=None
):
    start = clock()
    routes = router()
    shared = [f for f, workers in routes.items() if len(workers) > 1]
    planned = clock()
    log = base / "claims.bin"
    log.write_bytes(b"")
    path = base / "queue.json"
    profile = first(source) if source is not None else None
    if profile:
        path.write_text(json.dumps(profile))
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
            feedback_start=start if feedback else None,
            inline={
                "private_priority": priority,
                "queue": str(log),
                "shared": shared,
                "method": method,
                "worker": w,
                "source": str(path) if profile else None,
            },
        )
        return indices, run

    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(worker, range(3)))
    trace = list(log.read_bytes())
    runs = [run for _, run in results]
    _, plan = partition(profile, ref["ids"], shared)
    shards = replay(plan, trace, runs)
    for w, (indices, run) in enumerate(results):
        observed = [[indices[i] for i in batch] for batch in run.pop("batches")]
        private = [i for i in indices if ref["ids"][i].split("::", 1)[0] not in shared]
        if priority:
            private.sort(key=lambda i: priority not in ref["ids"][i])
        shards[w] = private + shards[w]
        if observed != plan or [indices[i] for i in run.pop("shards")[w]] != shards[w]:
            raise ValueError("Partial queue disagreement")
    if sorted(i for part in shards for i in part) != list(range(len(ref["ids"]))):
        raise ValueError("Partial queue coverage drift")
    return {
        "routes": routes,
        "trace": trace,
        "shards": shards,
        "runs": runs,
        "route_ns": planned - start,
        "publish_ns": published - start,
        "wall_ns": clock() - start,
    }


if __name__ == "__main__":
    panel, old, new, seed = {
        "scipy": (SCI, SCI_OLD, SCI_NEW, 2077),
        "numpy": (NUMPY, NP_OLD, NP_NEW, 2078),
    }[sys.argv[1]]
    main(
        Path(sys.argv[2]),
        panel=panel,
        methods=METHODS,
        seed=seed,
        job=job,
        old=old,
        new=new,
    )
