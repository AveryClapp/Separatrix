"""D76. Choose the replication width of one heavy file under setup uncertainty."""

from .crossing import improve, loads_for
from .route import positions
from .slope import estimate

WIDTHS = {"one": (1,), "three": (3,), "adaptive": (1, 2, 3)}
METHODS = ["cyclic", "median", "lpt", "lpt_one", "delta", "robust", *WIDTHS]


def placement(source, jobs, method):
    groups = positions(source["ids"])
    times = source["samples"][0]["us"]
    if len(groups) < 3 or len(times) != len(source["ids"]) or min(times) < 0:
        raise ValueError("Invalid stripe history")
    rates = (estimate(jobs), 50)

    def price(indices, copies):
        work = sum(times[i] for i in indices)
        return tuple(work + r * copies for r in rates)

    costs = {f: price(g, len(g)) for f, g in groups.items()}

    def stripes(heavy, width):
        indices = groups[heavy]
        return {w: price(indices[w::width], len(indices)) for w in range(width)}

    return choose(
        costs, {f: len(g) for f, g in groups.items()}, stripes, WIDTHS[method]
    )


def choose(costs, counts, stripes, widths):
    total = tuple(map(sum, zip(*costs.values())))
    heavy, *rest = sorted(costs, key=lambda f: -costs[f][0])

    def candidate(width):
        # Integer keys are virtual, pinned stripes. File names are strings.
        owners = list(range(width))
        weights = stripes(heavy, width)
        routes = {w: [w] for w in owners}
        loads = [weights[w][0] for w in owners] + [0] * (3 - width)
        for f in rest:
            w = loads.index(min(loads))
            routes[f] = [w]
            weights[f] = costs[f]
            loads[w] += costs[f][0]
        setup = dict.fromkeys(weights, 0)
        best = improve(routes, weights, setup, pinned=owners, total_cost=total)
        score = max(
            3 * v[k] - total[k]
            for v in loads_for(best, weights, setup)
            for k in range(2)
        )
        return score, width, {heavy: owners, **{f: best[f] for f in rest}}

    return min(candidate(w) for w in widths if w <= counts[heavy])[2]
