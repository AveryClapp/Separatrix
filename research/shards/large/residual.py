"""D63–67. Minimize excess wall time under variable protocol overhead."""

import sys
from functools import partial
from pathlib import Path
from time import perf_counter_ns as clock

from .crossing import continuous, exhaustive_step_search, improve
from .frame import SOURCE, TARGET
from .replica import METHODS as CONTROLS
from .reserve import job as baseline
from .reserve import partial_trial, positions, routed_trial
from .run import AGGREGATE_PANEL, CORE_PANEL, MATRICES_PANEL, SIGNAL_PANEL
from .series import size_route
from .sklearn_transfer import main

NP = {"numpy": "2.3.1", "scipy": "1.15.2"}
SCI = {**NP, "scipy": "1.16.0"}
SCI_NEW = {**NP, "scipy": "1.17.0"}
SEARCH = ("crossing", "local", "refine")
PANELS = {
    "signal": (SIGNAL_PANEL, SCI, SCI_NEW, 2091),
    "matrices": (MATRICES_PANEL, SCI, SCI_NEW, 2092),
    "groupby": (
        AGGREGATE_PANEL,
        {**SOURCE, "python-dateutil": "2.9.0.post0"},
        {**TARGET, "python-dateutil": "2.9.0.post0"},
        2088,
    ),
    "core": (CORE_PANEL, NP, {**NP, "numpy": "2.3.2"}, 2089),
    "compile": (CORE_PANEL, NP, {**NP, "numpy": "2.3.2"}, 2090),
}
SCENARIOS = {"lpt_one": (2,), "phase": (0,), "nominal": (2,), "interval": (1, 3)}
METHODS = [*CONTROLS, "reserve_one", *SCENARIOS]


def methods(project):
    if project in ("signal", "matrices"):
        return [*METHODS, "indivisible", *SEARCH]
    return METHODS + (["indivisible"] if project == "compile" else [])


def excess(routes, costs, setup, peaks=None):
    """Six times the excess over the no-replication average in microseconds."""
    worst = 0
    for scenario in range(len(next(iter(costs.values())))):
        loads = [0, 0, 0]
        total = extra = largest = 0
        for f, owners in routes.items():
            work = costs[f][scenario]
            total += work + setup[f]
            for w in owners:
                loads[w] += setup[f]
            if len(owners) == 1:
                loads[owners[0]] += work
            else:
                extra += 2 * setup[f]
                if peaks is not None:
                    largest = max(largest, peaks[f][scenario])
        worst = max(worst, 3 * max(max(loads), min(loads) + largest) - total, extra)
    return worst


def route(source, method, *, search=improve):
    groups = positions(source["ids"])
    phase = source["phase_us"]
    protocol = source["samples"][0]["us"]
    if (
        len(groups) < 4
        or len(phase) != len(protocol)
        or len(phase) != len(source["ids"])
        or any(min(t, u) < 0 or t + 2 < u for t, u in zip(protocol, phase))
    ):
        raise ValueError("Invalid phase profile")
    setup = {f: 100 * len(g) for f, g in groups.items()}
    costs = {}
    items = {} if method in SEARCH else None
    peaks = {} if method == "indivisible" else None
    scenarios = SCENARIOS[
        "interval" if peaks is not None or items is not None else method
    ]
    weights = {}
    for f, g in groups.items():
        p = sum(phase[i] for i in g)
        r = sum(max(0, protocol[i] - phase[i]) for i in g)
        costs[f] = tuple(2 * p + k * r for k in scenarios)
        if peaks is not None:
            peaks[f] = tuple(
                max(2 * phase[i] + k * max(0, protocol[i] - phase[i]) for i in g)
                for k in scenarios
            )
        if items is not None:
            items[f] = [
                (
                    2 * phase[i] + max(0, protocol[i] - phase[i]),
                    2 * phase[i] + 3 * max(0, protocol[i] - phase[i]),
                )
                for i in g
            ]
        weights[f] = setup[f] + 2 * (p + (0 if method == "phase" else r))

    def candidate(shared):
        routes = size_route(weights, ("", [f for f in groups if f != shared]))
        if shared is not None:
            routes[shared] = [0, 1, 2]
        return routes

    if items is not None:

        def score(r):
            return continuous(r, costs, setup, items)

        if method != "crossing":
            intact = search(candidate(None), costs, setup)
            if method == "local":
                return intact
        best = min(map(candidate, [None, *groups]), key=score)
        return best if method == "crossing" else min(intact, best, key=score)
    if method == "lpt_one":
        return candidate(None)
    return min(
        map(candidate, [None, *groups]),
        key=lambda routes: excess(routes, costs, setup, peaks),
    )


def job(base, source, ref, method, panel, *, search=improve):
    if method not in SCENARIOS and method not in ("indivisible", *SEARCH):
        profiles = {"ids": source["ids"], "samples": source["samples"]}
        return baseline(base, profiles, ref, method, panel)
    start = clock()
    routes = route(source, method, search=search)
    shared = any(len(v) > 1 for v in routes.values())
    elapsed = clock() - start
    if shared:
        result = partial_trial(base, ref, method, panel, lambda: routes, source)
    else:
        result = routed_trial(
            base, None, ref, "static", panel=panel, router=lambda _: routes
        )
    for k in ("route_ns", "publish_ns", "wall_ns"):
        result[k] += elapsed
    return result


if __name__ == "__main__":
    panel, old, new, seed = PANELS[sys.argv[1]]
    main(
        Path(sys.argv[2]),
        panel=panel,
        old=old,
        new=new,
        methods=methods(sys.argv[1]),
        # Reproduce the original D66–67 planning cost.
        job=partial(job, search=exhaustive_step_search),
        seed=seed,
        include_phases=True,
    )
