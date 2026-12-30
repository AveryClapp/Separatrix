"""D45. Route whole files around an explicit scenario split of one heavy file."""

import sys
from pathlib import Path

from .cold_numpy import PANEL, SOURCE, TARGET, main
from .pool import placement
from .replica import METHODS as CONTROLS
from .replica import positions, routed_trial, run_job
from .run import scenario

METHODS = [*CONTROLS, "robust", "anchor_one", "anchor"]


def first(source):
    return {"ids": source["ids"], "samples": source["samples"][:1]}


def anchor(source):
    groups = positions(source["ids"])
    if len(groups) < 3 or not source["samples"]:
        raise ValueError("Need three files and a history")
    samples = [s["us"] for s in source["samples"]]
    costs = {
        f: [sum(v[i] for i in indices) + 50 * len(indices) for v in samples]
        for f, indices in groups.items()
    }
    order = sorted(groups, key=lambda f: -max(costs[f]))
    heavy = order[0]
    if 3 * max(costs[heavy]) <= sum(map(max, costs.values())):
        return placement(source)
    indices = groups[heavy]
    times = [[v[i] for i in indices] for v in samples]
    parts = scenario(times, 3)
    loads = [
        [sum(v[i] for i in part) + 50 * len(indices) for v in times] for part in parts
    ]
    routes = {heavy: [0, 1, 2]}
    for f in order[1:]:
        options = [[x + y for x, y in zip(load, costs[f])] for load in loads]
        w = min(range(3), key=lambda w: (max(options[w]), sum(options[w]), w))
        loads[w] = options[w]
        routes[f] = [w]
    return routes


def job(base, source, ref, method, panel):
    if method == "robust":
        return routed_trial(base, source, ref, "static", panel=panel, router=placement)
    if method in ("anchor", "anchor_one"):
        profile = first(source) if method == "anchor_one" else source
        return routed_trial(
            base, profile, ref, "protocol_beam", panel=panel, router=anchor
        )
    return run_job(base, source, ref, method, panel)


if __name__ == "__main__":
    main(
        Path(sys.argv[1]),
        panel=PANEL,
        methods=METHODS,
        seed=2070,
        job=job,
        old=SOURCE,
        new=TARGET,
    )
