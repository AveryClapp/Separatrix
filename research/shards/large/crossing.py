"""Continuous excess bound and intact file neighborhood search."""

from fractions import Fraction
from itertools import combinations


def loads_for(routes, costs, setup):
    loads = [[0, 0] for _ in range(3)]
    for f, owners in routes.items():
        for w in owners:
            for k in range(2):
                loads[w][k] += setup[f] + (costs[f][k] if len(owners) == 1 else 0)
    return loads


def intersections(loads):
    for a, b in combinations(loads, 2):
        left = a[0] - b[0]
        right = a[1] - b[1]
        if left * right < 0:
            yield Fraction(left, left - right)


def continuous(routes, costs, setup, items):
    """Return six times worst excess. All input durations are doubled."""
    loads = loads_for(routes, costs, setup)
    total = [sum(v[k] + setup[f] for f, v in costs.items()) for k in range(2)]
    shared = [f for f, w in routes.items() if len(w) > 1]
    if not shared:
        return max(3 * v[k] - total[k] for v in loads for k in range(2))
    (f,) = shared
    worst = 2 * setup[f]
    for x in (Fraction(0), Fraction(1), *intersections(loads)):
        n, d = x.numerator, x.denominator

        def at(pair, n=n, d=d):
            return pair[0] * (d - n) + pair[1] * n

        worker = list(map(at, loads))
        peak = max(map(at, items[f]))
        bound = max(max(worker), min(worker) + peak)
        worst = max(worst, Fraction(3 * bound - at(total), d))
    return worst


def neighbors(routes):
    for f, (owner,) in routes.items():
        for w in range(3):
            if owner != w and list(routes.values()).count([owner]) > 1:
                yield {**routes, f: [w]}
    for a, b in combinations(routes, 2):
        if routes[a] != routes[b]:
            yield {**routes, a: routes[b], b: routes[a]}


def exhaustive_step_search(routes, costs, setup):
    """Best strictly improving move or swap, in manifest order."""
    current = {f: routes[f] for f in costs}

    def score(r):
        return continuous(r, costs, setup, None)

    for _ in range(4):
        best = min((current, *neighbors(current)), key=score)
        if best is current:
            break
        current = best
    return current


def shifted(excesses, src, dst, x, y):
    """Transfer excess (x,y) from src to dst, keeping the third load."""
    a, b = excesses[src]
    c, d = excesses[dst]
    e, f = excesses[3 - src - dst]
    return max(a - x, b - y, c + x, d + y, e, f)


def improve(routes, costs, setup, *, pinned=(), total_cost=None):
    """Score the same neighborhood using constant work per move or swap."""
    current = {f: routes[f] for f in costs}
    weights = {
        f: (3 * (a + setup[f]), 3 * (b + setup[f])) for f, (a, b) in costs.items()
    }
    total = [sum(v[k] + setup[f] for f, v in costs.items()) for k in range(2)]
    if total_cost is not None:
        total = total_cost
    movable = [f for f in current if f not in pinned]
    for _ in range(4):
        loads = loads_for(current, costs, setup)
        excesses = [(3 * a - total[0], 3 * b - total[1]) for a, b in loads]
        best = max(map(max, excesses))
        change = None
        counts = [0, 0, 0]
        for (w,) in current.values():
            counts[w] += 1
        for f in movable:
            (src,) = current[f]
            if counts[src] < 2:
                continue
            for dst in range(3):
                if src == dst:
                    continue
                score = shifted(excesses, src, dst, *weights[f])
                if score < best:
                    best = score
                    change = (f, None, src, dst)
        for f, g in combinations(movable, 2):
            src, dst = current[f][0], current[g][0]
            if src == dst:
                continue
            a, b = weights[f]
            c, d = weights[g]
            score = shifted(excesses, src, dst, a - c, b - d)
            if score < best:
                best = score
                change = (f, g, src, dst)
        if change is None:
            break
        f, g, src, dst = change
        current[f] = [dst]
        if g is not None:
            current[g] = [src]
    return current
