"""D40. Preserve shared process setup in scenario-aware file placement."""

import sys
from functools import partial
from pathlib import Path

from .groupby import files
from .replica import METHODS as CONTROLS
from .replica import routed_trial, run_job
from .run import POOL_PANEL as PANEL
from .sklearn_transfer import TARGET as SOURCE
from .sklearn_transfer import main

TARGET = {**SOURCE, "scikit-learn": "1.8.0"}
PAIR = (
    "feature_selection/tests/test_mutual_info.py",
    "feature_selection/tests/test_rfe.py",
)


def placement(source, *, affinity=(), apart=False):
    """Place indivisible groups by their peak across aligned source runs."""
    costs = files(source, dispatch=0)
    if (
        not source["samples"]
        or not set(affinity).issubset(costs)
        or len(set(affinity)) != len(affinity)
    ):
        raise ValueError("Invalid affinity or missing observations")
    units = {}
    for f, (times, setup) in costs.items():
        key = affinity if f in affinity else (f,)
        total = units.setdefault(key, [0] * len(times))
        for i, t in enumerate(times):
            total[i] += t + setup
    if len(units) < 3:
        raise ValueError("Need at least three units")
    loads = [[0] * len(source["samples"]) for _ in range(3)]
    routes = {}
    for unit in sorted(units, key=lambda k: -max(units[k])):
        options = [[x + y for x, y in zip(load, units[unit])] for load in loads]
        worker = min(range(3), key=lambda w: (max(options[w]), sum(options[w]), w))
        loads[worker] = options[worker]
        for f in unit:
            routes[f] = [worker]
    if apart:
        if len(affinity) != 2:
            raise ValueError("Intervention requires a pair")
        moved, fixed = affinity
        other = [w for w in range(3) if w != routes[fixed][0]]
        routes[moved] = [min(other, key=lambda w: max(loads[w]))]
    return routes


ROUTERS = {
    "robust": placement,
    "apart": partial(placement, affinity=PAIR, apart=True),
    "pool": partial(placement, affinity=PAIR),
}
METHODS = [*CONTROLS, *ROUTERS]


def job(base, source, ref, method, panel):
    if method in ROUTERS:
        return routed_trial(
            base, source, ref, "static", panel=panel, router=ROUTERS[method]
        )
    return run_job(base, source, ref, method, panel)


if __name__ == "__main__":
    main(
        Path(sys.argv[1]),
        panel=PANEL,
        methods=METHODS,
        seed=2065,
        job=job,
        old=SOURCE,
        new=TARGET,
    )
