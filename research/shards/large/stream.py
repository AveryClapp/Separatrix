"""Claim uncollected files only after completing earlier work."""

import sysconfig
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path
from time import perf_counter_ns as clock

from . import pilot, scout
from .anchor_order import worker as reserved_worker
from .entropy import features
from .route import positions
from .run import execute

BYTE_POLICIES = ("stream_bytes", "stream_bytes_top")
STRIPED = ("stream_top", "stream_bytes_top")
PANDAS = ("stream_bytes", "stream", "stream_top")
POLICIES = (*PANDAS, "stream_bytes_top", *pilot.RATES, *scout.RATES)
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
            len(v)
            != (1 if method in (*BYTE_POLICIES, *pilot.RATES, *scout.RATES) else 3)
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


def layout(shared):
    # Boolean plans retain the original private file after a stripe.
    if type(shared) is bool:
        return 0, 3 + int(shared)
    if type(shared) is not int or shared not in (1, 2, 3):
        raise ValueError("Invalid stripe width")
    return shared, 4 - shared


def replay(
    ids,
    files,
    shared,
    trace,
    runs,
    ref=None,
    *,
    priority=None,
    rule=None,
    probe=None,
    reserved=None,
    bundle=None,
    tail=None,
):
    groups = positions(ids)
    if reserved is not None and (rule or probe):
        raise ValueError("Reservation conflicts with pilot")
    early = reserved_worker(files, shared, reserved)
    if rule:
        count = len(groups[files[0]])
        shared = pilot.split(count, rule)
        for w, r in enumerate(runs):
            if (
                r["pilot_count"] != count
                or type(r["pilot_count"]) is not int
                or not 0 <= r["wait_ns"] < r["plan_ns"]
                or (w == 0) != (r["wait_ns"] == 0)
            ):
                raise ValueError("Pilot observation drift")
    width, offset = layout(shared)
    if bundle is not None:
        if shared is not False or rule or probe or reserved or priority:
            raise ValueError("Incompatible file bundle")
        offset = bundle_offset(bundle, files)
    if width and (rule or probe or reserved or priority):
        raise ValueError("Incompatible width plan")
    if rule:
        offset = 3
    if (
        len(runs) != 3
        or len(trace) != len(files) - offset
        or set(groups) != set(files)
        or any(type(w) is not int or w not in range(3) for w in trace)
    ):
        raise ValueError("Invalid file log")
    if tail is not None and (
        type(tail) is not int
        or not 0 <= tail <= len(trace)
        or shared is not False
        or rule
        or probe
        or bundle
        or priority
        or reserved
    ):
        raise ValueError("Invalid tail plan")
    left = deque(range(len(trace)))
    boundary = len(trace) - (tail or 0)
    assignments = [[], [], []]
    for owner in trace:
        index = left.pop() if owner == 0 and left[-1] >= boundary else left.popleft()
        assignments[owner].append(index)
    shards = []
    for w, run in enumerate(runs):
        claims = assignments[w]
        claimed = [files[offset + i] for i in claims]
        if probe:
            owned, replicas = scout.ownership(files, groups, probe, run, w, claimed)
        elif bundle is not None:
            owned = files[:bundle] if w == 0 else [files[bundle + w - 1]]
        elif width:
            owned = [files[max(0, w - width + 1)]]
        elif rule:
            owned = [files[w]] + ([files[0]] if w and shared else [])
        else:
            owned = files[: int(shared)] + [files[int(shared) + w]]
            if w == early:
                owned.reverse()
        if not probe:
            owned += claimed
        if (
            claims != run["claims"]
            or len(run["collect_ns"]) != len(owned)
            or min(run["collect_ns"]) <= 0
            or sum(run["collect_ns"]) + run["plan_ns"] >= run["process_ns"]
        ):
            raise ValueError("File claim drift")
        collected = [i for f in owned for i in groups[f]]
        local = list(range(len(collected)))
        if probe:
            local = []
            pos = 0
            for f in owned:
                end = pos + len(groups[f])
                local.extend(
                    range(pos + w, end, 3) if f in replicas else range(pos, end)
                )
                pos = end
        elif width:
            if w < width:
                count = len(groups[files[0]])
                local[:count] = range(w, count, width)
        elif shared:
            start = len(groups[owned[0]]) if (w and rule) or w == early else 0
            end = start + len(groups[files[0]])
            local[start:end] = range(start + w, end, 3)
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


def bundle_offset(count, files):
    if type(count) is not int or not 1 <= count <= len(files) - 2:
        raise ValueError("Invalid file bundle")
    return count + 2


def trial(
    base,
    ref,
    method,
    panel,
    *,
    notify=False,
    feedback=False,
    priority=None,
    prior=None,
    protocol=False,
    dispatch=None,
    bundle_dispatch=None,
    steal_dispatch=None,
    filter_cache=False,
    bytecode=None,
    stable_examples=False,
    reserved=None,
):
    start = clock()
    root = Path(sysconfig.get_path("platlib")) / panel[0]
    values = {
        f: [(root / f).stat().st_size]
        if method in (*BYTE_POLICIES, *pilot.RATES, *scout.RATES)
        else features((root / f).read_bytes())
        for f in panel[1]
    }
    bundle = tail = None
    if steal_dispatch is not None:
        if (
            dispatch
            or bundle_dispatch
            or method != "stream_bytes"
            or prior
            or priority
            or reserved
        ):
            raise ValueError("Incompatible tail")
        files, tail = steal_dispatch(values)
        if (
            sorted(files) != sorted(panel[1])
            or type(tail) is not int
            or not 0 <= tail <= len(files) - 3
        ):
            raise ValueError("Invalid tail plan")
        shared = False
    elif bundle_dispatch is not None:
        if dispatch or method != "stream_bytes" or prior or priority or reserved:
            raise ValueError("Incompatible file bundle")
        files, bundle = bundle_dispatch(values)
        if sorted(files) != sorted(panel[1]):
            raise ValueError("File bundle drift")
        bundle_offset(bundle, files)
        shared = False
    elif dispatch is None:
        files = order(panel, values, method)
        shared = method in STRIPED
    else:
        files, shared = dispatch()
        if (
            method != "stream_bytes"
            or sorted(files) != sorted(panel[1])
            or len(files) < layout(shared)[1]
        ):
            raise ValueError("Invalid live dispatch")
    if prior is not None:
        files = prioritize(files, prior, priority)
    rule = (
        (pilot.RATES[method], sum(v[0] for v in values.values()))
        if method in pilot.RATES
        else None
    )
    probe = (
        (scout.RATES[method], sum(v[0] for v in values.values()))
        if method in scout.RATES
        else None
    )
    early = reserved_worker(files, shared, reserved)
    planned = clock()
    log = base / "files.bin"
    log.write_bytes(b"")
    if rule:
        Path(str(log) + ".count").unlink(missing_ok=True)
    if probe:
        for path in scout.logs(str(log)):
            Path(path + ".count").unlink(missing_ok=True)
    published = clock()

    def worker(w):
        return execute(
            base,
            panel,
            files_subset=files,
            bytecode=bytecode,
            stable_examples=stable_examples,
            protocol=protocol,
            notify=notify,
            feedback_start=start if feedback else None,
            reference=ref if feedback else None,
            inline={
                "worker": w,
                "stream": str(log),
                "shared": shared if type(shared) is bool else False,
                "width": layout(shared)[0],
                "file_priority": priority,
                "bundle": bundle,
                "tail": tail,
                "private_first": w == early,
                "pilot": rule,
                "scout": probe,
                "filter_cache": filter_cache,
            },
        )

    with ThreadPoolExecutor(max_workers=3) as pool:
        runs = list(pool.map(worker, range(3)))
    trace = list(log.read_bytes())
    shards = replay(
        ref["ids"],
        files,
        shared,
        trace,
        runs,
        ref,
        priority=priority,
        rule=rule,
        probe=probe,
        reserved=reserved,
        bundle=bundle,
        tail=tail,
    )
    return {
        "features": values,
        "trace": trace,
        "shards": shards,
        "runs": runs,
        "route_ns": planned - start,
        "publish_ns": published - start,
        "wall_ns": clock() - start,
    }
