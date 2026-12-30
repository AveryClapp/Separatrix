"""D41. Bound correlated intra-file delays from one prior job."""

import sys
from functools import partial
from math import isqrt
from pathlib import Path

from .frame import main
from .pool import placement
from .replica import METHODS as CONTROLS
from .replica import positions, routed_trial, run_job
from .run import INDEX_PANEL as PANEL


def bound(load, squares, *, stress=True):
    return load + (isqrt(squares) // 4 if stress else 0)


def schedule(source, *, stress=True):
    groups = positions(source["ids"])
    if len(groups) < 3 or not source["samples"]:
        raise ValueError("Expected three or more files and a historical run")
    times = source["samples"][0]["us"]
    if len(times) != len(source["ids"]) or min(times) < 0:
        raise ValueError("Invalid timings")
    costs = {}
    for f, indices in groups.items():
        total = sum(times[i] for i in indices)
        costs[f] = total + 50 * len(indices), total**2
    score = partial(bound, stress=stress)
    loads = [(0, 0)] * 3
    routes = {}
    for f in sorted(costs, key=lambda f: -score(*costs[f])):
        cost, squares = costs[f]
        choices = [(x + cost, y + squares) for x, y in loads]
        w = min(range(3), key=lambda w: score(*choices[w]))
        loads[w] = choices[w]
        routes[f] = [w]
    return routes


ROUTERS = {
    "robust": placement,
    "first": partial(schedule, stress=False),
    "ellipsoid": schedule,
}
METHODS = [*CONTROLS, *ROUTERS]


def job(base, source, ref, method):
    if method in ROUTERS:
        return routed_trial(
            base, source, ref, "static", panel=PANEL, router=ROUTERS[method]
        )
    return run_job(base, source, ref, method, PANEL)


if __name__ == "__main__":
    main(Path(sys.argv[1]), panel=PANEL, methods=METHODS, seed=2066, run_job=job)
