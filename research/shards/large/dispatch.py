"""Deterministic queue construction and replay without a pytest dependency."""

from statistics import median

QUEUES = ("fifo", "duration", "novelty")


def batches(source, ids, method):
    if method == "fifo":
        return [list(range(i, min(i + 8, len(ids)))) for i in range(0, len(ids), 8)]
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
