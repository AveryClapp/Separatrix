"""Within-build distances, cross-build alignment and baseline-only scheduling."""
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from math import comb, fsum
from random import Random
from statistics import fmean

from separatrix.detector.metric import edge_multiset


@dataclass
class Pair:
    """One nearby input pair measured entirely in one block-ID namespace."""
    distances: dict
    reached: set
    crossings: set


def measure(symbol, left, right):
    """Normalize outgoing bucket changes by edge union mass for each source."""
    paths = [[symbol[i] for i in trace] for trace in (left, right)]
    reached = set(paths[0]) | set(paths[1])
    crossings = {tuple(sorted((u, v))) for path in paths
                 for u, v in zip(path, path[1:]) if u != v}
    a, b = edge_multiset(left), edge_multiset(right)
    delta, mass = Counter(), Counter()
    for edge in a.keys() | b.keys():
        owner = symbol[edge[0]]
        x, y = a.get(edge, 0), b.get(edge, 0)
        delta[owner] += abs(x - y)
        mass[owner] += max(x, y)
    return Pair({f: delta[f] / mass[f] for f in mass}, reached, crossings)


def interval(samples):
    """Linearly interpolated 95% percentile interval."""
    values = sorted(samples)

    def quantile(p):
        t = (len(values) - 1) * p
        i = int(t)
        return values[i] + (t - i) * (values[min(i + 1, len(values) - 1)] - values[i])
    return [quantile(.025), quantile(.975)]


def compare(base, head, symbols):
    """Compare aligned responses. Bootstrap only paired signed differences."""
    if not base or len(base) != len(head) or not symbols:
        raise ValueError("Expected aligned functions and equally many nonempty pairs")
    rows = []
    for f in sorted(symbols):
        old = [p.distances.get(f, 0) for p in base]
        new = [p.distances.get(f, 0) for p in head]
        shifts = [b - a for a, b in zip(old, new)]
        reach = sum((f in b.reached) - (f in a.reached) for a, b in zip(base, head))
        rng = Random(42)
        ci = ([shifts[0]] * 2 if min(shifts) == max(shifts) else
              interval(fmean(rng.choices(shifts, k=len(shifts))) for _ in range(1000)))
        rows.append(dict(function=f, base=fmean(old), head=fmean(new),
                         signed=fmean(shifts), interval=ci, absolute=fmean(map(abs, shifts)),
                         coverage_change=abs(reach) / len(base)))
    return sorted(rows, key=lambda r: (-r["absolute"], r["function"]))


def cut(vertices, edges, pinned, cost=45):
    """Minimum source-side set via augmenting paths on integer residuals."""
    source, sink = object(), object()
    residual = defaultdict(Counter)
    for (u, v), capacity in edges.items():
        residual[u][v] += capacity
        residual[v][u] += capacity
    for u in sorted(vertices):
        residual[u][sink] = cost
        if u in pinned:
            # More expensive than including every vertex.
            residual[source][u] = 1 + cost * len(vertices)

    while True:
        queue = deque([source])
        parent = {source: None}
        while queue and sink not in parent:
            u = queue.popleft()
            for v, capacity in residual[u].items():
                if capacity > 0 and v not in parent:
                    parent[v] = u
                    queue.append(v)
        if sink not in parent:
            return set(parent) - {source}
        path = []
        v = sink
        while v != source:
            path.append((parent[v], v))
            v = parent[v]
        flow = min(residual[u][v] for u, v in path)
        for u, v in path:
            residual[u][v] -= flow
            residual[v][u] += flow


def schedule(pairs, changed, *, use_cut=True):
    """Rank input pairs from base observations and changed symbols alone."""
    visits, crosses = defaultdict(set), Counter()
    for i, pair in enumerate(pairs):
        for f in pair.reached:
            visits[f].add(i)
        crosses.update(pair.crossings)
    edges = {(u, v): round(100 * count / len(visits[u] | visits[v]))
             for (u, v), count in sorted(crosses.items())}
    region = cut(set(visits) | changed, edges, changed) if use_cut else changed
    coverage = [len(p.reached & changed) for p in pairs]

    def rank(functions):
        return [(fsum(p.distances.get(f, 0) for f in functions), n) for p, n in zip(pairs, coverage)]

    return region, {"cut": rank(region), "local": rank(changed),
                    "coverage": coverage, "uniform": [0] * len(pairs)}


def hit_probability(scores, detected, budget):
    """Chance of detecting at least one mismatch with uniform boundary ties."""
    if not 0 < budget <= len(scores) or len(scores) != len(detected):
        raise ValueError("Invalid budget or labels")
    boundary = sorted(scores, reverse=True)[budget - 1]
    tied = [d for s, d in zip(scores, detected) if s == boundary]
    if any(d for s, d in zip(scores, detected) if s > boundary):
        return 1.
    k = budget - sum(s > boundary for s in scores)
    return 1 - comb(len(tied) - sum(tied), k) / comb(len(tied), k)
