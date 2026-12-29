"""Minimize maximum worker load with a one-time setup per suite on each worker."""

import json
from argparse import ArgumentParser
from pathlib import Path

POLICIES = ("lpt", "greedy", "whole", "exact")


def schedule(tasks, setup, workers, policy="exact", limit=100_000):
    """Tasks are (suite, duration) pairs. All times use the same integer unit."""
    if policy not in (*POLICIES, "hybrid") or type(workers) is not int or workers < 1:
        raise ValueError("Unknown policy or invalid worker count")
    if type(limit) is not int or limit < 0 or not tasks:
        raise ValueError("Require tasks and a nonnegative search budget")
    groups = {}
    for i, (suite, cost) in enumerate(tasks):
        if not isinstance(suite, str) or not suite or suite not in setup:
            raise ValueError("Each task needs a named suite with a setup charge")
        if any(type(x) is not int or x < 0 for x in (cost, setup[suite])):
            raise ValueError("Use nonnegative integer times")
        groups.setdefault(suite, []).append(i)
    totals = {s: setup[s] + sum(tasks[i][1] for i in ids) for s, ids in groups.items()}
    single_copy = sum(totals.values())
    lower = max(
        (single_copy + workers - 1) // workers,
        max(setup[s] + cost for s, cost in tasks),
    )
    order = sorted(range(len(tasks)), key=lambda i: -tasks[i][1])

    def greedy(mode):
        bins = [[] for _ in range(workers)]
        loads = [0] * workers
        seen = [set() for _ in bins]
        if mode == "whole":
            for suite in sorted(groups, key=lambda s: -totals[s]):
                w = min(range(workers), key=loads.__getitem__)
                bins[w].extend(groups[suite])
                loads[w] += totals[suite]
        else:
            raw = [0] * workers
            split = {s for s in groups if totals[s] * workers > single_copy}
            for i in order:
                if mode == "hybrid" and tasks[i][0] not in split:
                    continue
                suite, cost = tasks[i]

                def charge(w, suite=suite, cost=cost):
                    return loads[w] + cost + (0 if suite in seen[w] else setup[suite])

                w = min(
                    range(workers), key=raw.__getitem__ if mode == "lpt" else charge
                )
                loads[w] = charge(w)
                raw[w] += cost
                bins[w].append(i)
                seen[w].add(suite)
            if mode == "hybrid":
                for suite in sorted(groups, key=lambda s: -totals[s]):
                    if suite not in split:
                        w = min(range(workers), key=loads.__getitem__)
                        bins[w].extend(groups[suite])
                        loads[w] += totals[suite]
        return bins, loads

    nodes, truncated = 0, False
    if policy != "exact":
        best, loads = greedy(policy)
    else:
        best, loads = min(
            (greedy(m) for m in ("whole", "greedy", "lpt")),
            key=lambda result: max(result[1]),
        )
        bins = [[] for _ in range(workers)]
        current = [0] * workers
        seen = [set() for _ in bins]
        # Place the most expensive suites first. Adjacent chunks aid symmetry pruning.
        search = [
            i
            for s in sorted(groups, key=lambda k: -totals[k])
            for i in sorted(groups[s], key=lambda j: -tasks[j][1])
        ]

        def visit(depth, minimum_work):
            nonlocal nodes, truncated, best, loads
            incumbent = max(loads)
            if incumbent == lower or minimum_work > workers * (incumbent - 1):
                return
            if depth == len(search):
                if max(current) < incumbent:
                    best, loads = [b.copy() for b in bins], current.copy()
                return
            if nodes >= limit:
                truncated = True
                return
            nodes += 1
            i = search[depth]
            suite, cost = tasks[i]
            opened = any(suite in s for s in seen)
            equivalent = set()
            for w in sorted(
                range(workers),
                key=lambda j: current[j] + (0 if suite in seen[j] else setup[suite]),
            ):
                state = (current[w], frozenset(seen[w]))
                if state in equivalent:
                    continue
                equivalent.add(state)
                fresh = suite not in seen[w]
                delta = cost + (setup[suite] if fresh else 0)
                if current[w] + delta >= max(loads):
                    continue
                bins[w].append(i)
                current[w] += delta
                seen[w].add(suite)
                visit(
                    depth + 1, minimum_work + (setup[suite] if opened and fresh else 0)
                )
                if fresh:
                    seen[w].remove(suite)
                current[w] -= delta
                bins[w].pop()
                if truncated or max(loads) == lower:
                    return

        if len(tasks) > 200:
            truncated = max(loads) > lower
        else:
            visit(0, single_copy)
    optimal = max(loads) == lower or (policy == "exact" and not truncated)
    return {
        "shards": [sorted(b) for b in best],
        "loads": loads,
        "makespan": max(loads),
        "lower_bound": max(loads) if optimal else lower,
        "optimal": optimal,
        "nodes": nodes,
    }


def balanced_ends(costs, count):
    """Minimize peak contiguous chunk cost, returning exclusive ends in input order."""
    if type(count) is not int or not 1 <= count <= len(costs):
        raise ValueError("Require one or more items per chunk")
    if any(type(v) is not int or v < 0 for v in costs):
        raise ValueError("Durations must be nonnegative integers")

    def boundaries(cap):
        ends, load = [], 0
        for i, cost in enumerate(costs):
            if load + cost > cap:
                ends.append(i)
                load = 0
            load += cost
        return ends + [len(costs)]

    low, high = max(costs), sum(costs)
    while low < high:
        mid = (low + high) // 2
        if len(boundaries(mid)) <= count:
            high = mid
        else:
            low = mid + 1
    # Refining an underfull partition cannot increase a nonnegative chunk sum.
    ends = set(boundaries(low))
    for i in range(1, len(costs)):
        if len(ends) == count:
            break
        ends.add(i)
    return sorted(ends)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--policy", choices=(*POLICIES, "hybrid"), default="hybrid")
    parser.add_argument("--limit", type=int, default=100_000)
    args = parser.parse_args()
    spec = json.loads(args.manifest.read_text())
    print(
        json.dumps(
            schedule(
                spec["tasks"], spec["setup"], spec["workers"], args.policy, args.limit
            ),
            indent=2,
        )
    )
