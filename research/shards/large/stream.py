"""Claim uncollected files only after completing earlier work."""

import sysconfig
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path
from time import perf_counter_ns as clock

from .entropy import features
from .route import positions
from .run import execute

BYTE_POLICIES = ("stream_bytes", "stream_bytes_top")
STRIPED = ("stream_top", "stream_bytes_top")
PANDAS = ("stream_bytes", "stream", "stream_top")
POLICIES = (*PANDAS, "stream_bytes_top")
METHODS = [
    "cyclic",
    "bytes",
    "median",
    "lpt_one",
    "adaptive",
    "slack",
    "static_single",
    *PANDAS,
]


def order(panel, values, method):
    names = panel[1]
    if (
        method not in POLICIES
        or set(values) != set(names)
        or len(names) < 4
        or any(
            len(v) != (1 if method in BYTE_POLICIES else 3)
            or any(type(x) is not int or x <= 0 for x in v)
            for v in values.values()
        )
    ):
        raise ValueError("Invalid stream inputs")
    totals = list(map(sum, zip(*values.values())))
    return sorted(
        names, key=lambda f: -max(Fraction(x, t) for x, t in zip(values[f], totals))
    )


def prioritize(files, prior, dependency):
    matches = {n.split("::", 1)[0] for n in prior if dependency in n}
    return sorted(files, key=lambda f: f not in matches)


def replay(ids, files, shared, trace, runs, ref=None, *, priority=None):
    groups = positions(ids)
    offset = int(shared) + 3
    if (
        len(runs) != 3
        or len(trace) != len(files) - offset
        or set(groups) != set(files)
        or any(type(w) is not int or w not in range(3) for w in trace)
    ):
        raise ValueError("Invalid file log")
    shards = []
    for w, run in enumerate(runs):
        claims = [i for i, owner in enumerate(trace) if owner == w]
        owned = (
            files[: int(shared)]
            + [files[int(shared) + w]]
            + [files[offset + i] for i in claims]
        )
        if (
            claims != run["claims"]
            or len(run["collect_ns"]) != len(owned)
            or min(run["collect_ns"]) <= 0
            or sum(run["collect_ns"]) + run["plan_ns"] >= run["process_ns"]
        ):
            raise ValueError("File claim drift")
        collected = [i for f in owned for i in groups[f]]
        local = [
            i
            for i in range(len(collected))
            if not shared or i >= len(groups[files[0]]) or i % 3 == w
        ]
        if priority:
            rank = {f: k for k, f in enumerate(owned)}

            def key(i, collected=collected, rank=rank):
                node = ids[collected[i]]
                return rank[node.split("::", 1)[0]], priority not in node

            local.sort(key=key)
        shard = [collected[i] for i in local]
        if ref is not None:
            if run.pop("ids") != [ids[i] for i in collected] or run.pop("outcomes") != [
                ref["outcomes"][i] for i in shard
            ]:
                raise ValueError("Stream collection or verdict drift")
            if run.pop("shards") != [local if k == w else [] for k in range(3)]:
                raise ValueError("Stream selection drift")
        shards.append(shard)
    if sorted(i for shard in shards for i in shard) != list(range(len(ids))):
        raise ValueError("Stream coverage drift")
    return shards


def trial(base, ref, method, panel, *, feedback=False, priority=None, prior=None):
    start = clock()
    root = Path(sysconfig.get_path("platlib")) / panel[0]
    values = {
        f: [(root / f).stat().st_size]
        if method in BYTE_POLICIES
        else features((root / f).read_bytes())
        for f in panel[1]
    }
    files = order(panel, values, method)
    if prior is not None:
        files = prioritize(files, prior, priority)
    shared = method in STRIPED
    planned = clock()
    log = base / "files.bin"
    log.write_bytes(b"")
    published = clock()

    def worker(w):
        return execute(
            base,
            panel,
            files_subset=files,
            feedback_start=start if feedback else None,
            reference=ref if feedback else None,
            inline={
                "worker": w,
                "stream": str(log),
                "shared": shared,
                "file_priority": priority,
            },
        )

    with ThreadPoolExecutor(max_workers=3) as pool:
        runs = list(pool.map(worker, range(3)))
    trace = list(log.read_bytes())
    shards = replay(ref["ids"], files, shared, trace, runs, ref, priority=priority)
    return {
        "features": values,
        "trace": trace,
        "shards": shards,
        "runs": runs,
        "route_ns": planned - start,
        "publish_ns": published - start,
        "wall_ns": clock() - start,
    }
