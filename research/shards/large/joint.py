"""D46. Schedule individual stragglers and intact files in one queue."""

import sys
from pathlib import Path
from statistics import median

from .anchor import PANEL, first, main
from .anchor import TARGET as SOURCE
from .anchor import job as baseline
from .replica import METHODS as CONTROLS
from .replica import positions, routed_trial

TARGET = {**SOURCE, "numpy": "2.3.2"}


def joint(source):
    ids = source["ids"]
    groups = positions(ids)
    samples = [s["us"] for s in source["samples"]]
    if (
        len(groups) < 3
        or len(set(ids)) != len(ids)
        or not samples
        or any(len(v) != len(ids) or min(v) < 0 for v in samples)
    ):
        raise ValueError("Expected unique IDs, three files and aligned timings")
    costs = {
        f: tuple(50 * len(g) + sum(v[i] for i in g) for v in samples)
        for f, g in groups.items()
    }
    largest = max(groups, key=lambda f: max(costs[f]))
    split = largest if 3 * max(costs[largest]) > sum(map(max, costs.values())) else None
    tasks = []
    routes = {}
    owners = {}
    for f, g in groups.items():
        if f == split:
            routes[f] = [0, 1, 2]
            tasks.extend((f, i, tuple(v[i] for v in samples)) for i in g)
        else:
            tasks.append((f, None, costs[f]))
    setup = 50 * len(groups[split]) if split else 0
    loads = [[setup] * len(samples) for _ in range(3)]
    for f, i, cost in sorted(tasks, key=lambda t: -max(t[2])):
        choices = [[x + y for x, y in zip(load, cost)] for load in loads]
        w = min(range(3), key=lambda w: (max(choices[w]), sum(choices[w]), w))
        loads[w] = choices[w]
        if i is None:
            routes[f] = [w]
        else:
            owners[ids[i]] = w
    return routes, owners


def point(source):
    values = [median(x) for x in zip(*(s["us"] for s in source["samples"]))]
    return {"ids": source["ids"], "samples": [{"us": values}]}


ROUTERS = {
    "joint_one": lambda s: joint(first(s)),
    "joint_point": lambda s: joint(point(s)),
    "joint": joint,
}
METHODS = [*CONTROLS, "robust", "anchor", *ROUTERS]


def job(base, source, ref, method, panel):
    if method in ROUTERS:
        return routed_trial(
            base, source, ref, "joint", panel=panel, router=ROUTERS[method]
        )
    return baseline(base, source, ref, method, panel)


if __name__ == "__main__":
    main(
        Path(sys.argv[1]),
        panel=PANEL,
        methods=METHODS,
        seed=2071,
        job=job,
        old=SOURCE,
        new=TARGET,
    )
