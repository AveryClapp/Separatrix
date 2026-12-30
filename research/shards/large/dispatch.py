"""Deterministic queue construction and replay without a pytest dependency."""

from itertools import groupby
from statistics import median

QUEUES = ("fifo", "duration", "novelty")


def batches(source, ids, method):
    if method == "fifo":
        return [list(range(i, min(i + 8, len(ids)))) for i in range(0, len(ids), 8)]
    if method == "family":
        # Novelty always places unmatched singletons before all matched work.
        plan = batches(source, ids, "novelty")
        known = set(source["ids"])
        count = sum(n not in known for n in ids)
        result = []
        for _, siblings in groupby(
            plan[:count], key=lambda b: ids[b[0]].partition("[")[0]
        ):
            indices = [batch[0] for batch in siblings]
            result.extend(indices[i : i + 8] for i in range(0, len(indices), 8))
        return result + plan[count:]
    if method not in QUEUES:
        raise ValueError("Unknown queue")
    times = source["samples"][0]["us"]
    if len(times) != len(source["ids"]) or not times or min(times) < 0:
        raise ValueError("Invalid history")
    lookup = dict(zip(source["ids"], times))
    default = median(times)

    def key(i):
        node = ids[i]
        return (method == "novelty" and node in lookup, -lookup.get(node, default))

    result = []
    pending = []
    for i in sorted(range(len(ids)), key=key):
        if ids[i] not in lookup or lookup[ids[i]] >= 20000:
            if pending:
                result.append(pending)
                pending = []
            result.append([i])
        else:
            pending.append(i)
            if len(pending) == 8:
                result.append(pending)
                pending = []
    if pending:
        result.append(pending)
    return result


def replay(plan, trace, runs):
    if (
        len(trace) != len(plan)
        or len(runs) != 3
        or any(type(w) is not int or w not in range(3) for w in trace)
    ):
        raise ValueError("Invalid ownership log")
    shards = [[], [], []]
    for w, run in enumerate(runs):
        claims = [i for i, owner in enumerate(trace) if owner == w]
        if (
            claims != run["claims"]
            or not 0 < run["dispatch_ns"] < run["process_ns"] - run["plan_ns"]
        ):
            raise ValueError("Claim drift")
        shards[w] = [i for j in claims for i in plan[j]]
    return shards


def partition(source, ids, shared):
    """Return private tests and globally consistent queue in local coordinates."""
    files = {shared} if isinstance(shared, str) else set(shared)
    private = []
    indices = []
    for i, n in enumerate(ids):
        (indices if n.split("::", 1)[0] in files else private).append(i)
    if not indices or {ids[i].split("::", 1)[0] for i in indices} != files:
        raise ValueError("Missing shared file")
    plan = batches(
        source, [ids[i] for i in indices], "fifo" if source is None else "novelty"
    )
    return private, [[indices[i] for i in batch] for batch in plan]
