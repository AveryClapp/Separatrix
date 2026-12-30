"""D55–59. Size the shared queue under three file-size proxies."""

import sys
import sysconfig
from functools import partial
from math import prod
from pathlib import Path
from time import perf_counter_ns as clock

from .entropy import features
from .entropy import job as proxy_job
from .expansion import estimate, placement
from .frame import main
from .replica import METHODS as CONTROLS
from .reserve import job as baseline
from .reserve import partial_trial
from .route import routed_trial
from .run import (
    ARITHMETIC_PANEL,
    ARRAY_PANEL,
    CONVERSION_PANEL,
    TIME_PANEL,
    WINDOW_PANEL,
)
from .series import size_route

PANELS = {
    "time": (TIME_PANEL, 2084),
    "array": (ARRAY_PANEL, 2080),
    "window": (WINDOW_PANEL, 2081),
    "conversion": (CONVERSION_PANEL, 2082),
    "arithmetic": (ARITHMETIC_PANEL, 2083),
}
PROXIES = ("compressed", "blend")
PARTIAL = ("single", "slack")
METHODS = [*CONTROLS, *PROXIES, "fifo", "reserve_one", *PARTIAL]


def methods(project):
    if project == "time":
        return METHODS + ["priced", "expanded", "budget"]
    return METHODS + (["priced"] if project in ("conversion", "arithmetic") else [])


def stress(weights, routes):
    """Worst score in twelfths of the common unit, without enumerating shocks."""
    worst = 0
    for c in range(3):
        work = [[], [], []]
        shared = 0
        column = [v[c] for v in weights.values()]
        for f, owners in routes.items():
            if len(owners) == 1:
                work[owners[0]].append(weights[f][c])
            else:
                shared += weights[f][c]
        # Each maximum is attained by tripling the largest eligible file.
        private = max(sum(group) + 2 * max(group) for group in work)
        total = sum(column) + 2 * max(column)
        worst = max(worst, max(12 * private, 4 * total) + 3 * shared)
    return worst


def route(values, method, panel):
    if method in ("expanded", "budget"):
        return placement(values, method, panel)
    package, names = panel
    if (
        method not in (*PARTIAL, "priced")
        or len(names) < 4
        or set(values) != set(names)
        or any(
            len(v) != 3 or any(type(x) is not int or x <= 0 for x in v)
            for v in values.values()
        )
    ):
        raise ValueError("Invalid proxy panel")
    totals = list(map(sum, zip(*values.values())))
    denominator = prod(totals)
    weights = {
        f: [x * (denominator // t) for x, t in zip(v, totals)]
        for f, v in values.items()
    }
    order = sorted(names, key=lambda f: -max(weights[f]))
    limit = 1 if method == "single" else min(3, len(names) - 3)
    candidates = []
    for n in range(0 if method == "priced" else 1, limit + 1):
        shared = order[:n]
        private = [f for f in names if f not in shared]
        routes = size_route({f: sum(weights[f]) for f in private}, (package, private))
        routes.update({f: [0, 1, 2] for f in shared})
        if method == "priced":
            candidates.append(routes)
            continue
        peak = max(
            sum(weights[f][c] for f in private if routes[f] == [w])
            for w in range(3)
            for c in range(3)
        )
        if 24 * peak <= 7 * denominator:
            break
    return min(candidates, key=lambda r: stress(weights, r)) if candidates else routes


def job(base, source, ref, method, *, panel):
    if method in PROXIES:
        return proxy_job(base, None, ref, method, panel)
    if method not in (*PARTIAL, "priced", "expanded", "budget"):
        return baseline(base, source, ref, method, panel)
    values = {}

    def router():
        package = Path(sysconfig.get_path("platlib")) / panel[0]
        for f in panel[1]:
            raw = (package / f).read_bytes()
            values[f] = features(raw)
            if method in ("expanded", "budget"):
                values[f].append(estimate(raw))
        return route(values, method, panel)

    if method in ("priced", "expanded"):
        start = clock()
        routes = router()
        elapsed = clock() - start
        if any(len(v) > 1 for v in routes.values()):
            result = partial_trial(base, ref, method, panel, lambda: routes)
        else:
            result = routed_trial(
                base, None, ref, "static", panel=panel, router=lambda _: routes
            )
        for key in ("route_ns", "publish_ns", "wall_ns"):
            result[key] += elapsed
    else:
        result = partial_trial(base, ref, method, panel, router)
    result["features"] = values
    return result


if __name__ == "__main__":
    panel, seed = PANELS[sys.argv[1]]
    main(
        Path(sys.argv[2]),
        panel=panel,
        methods=methods(sys.argv[1]),
        seed=seed,
        run_job=partial(job, panel=panel),
    )
