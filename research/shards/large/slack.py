"""D55–56. Size the shared queue under three file-size proxies."""

import sys
import sysconfig
from functools import partial
from math import prod
from pathlib import Path

from .entropy import features
from .entropy import job as proxy_job
from .frame import main
from .replica import METHODS as CONTROLS
from .reserve import job as baseline
from .reserve import partial_trial
from .run import ARRAY_PANEL, WINDOW_PANEL
from .series import size_route

PANELS = {"array": (ARRAY_PANEL, 2080), "window": (WINDOW_PANEL, 2081)}
PROXIES = ("compressed", "blend")
PARTIAL = ("single", "slack")
METHODS = [*CONTROLS, *PROXIES, "fifo", "reserve_one", *PARTIAL]


def route(values, method, panel):
    package, names = panel
    if (
        method not in PARTIAL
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
    for n in range(1, limit + 1):
        shared = order[:n]
        private = [f for f in names if f not in shared]
        routes = size_route({f: sum(weights[f]) for f in private}, (package, private))
        peak = max(
            sum(weights[f][c] for f in private if routes[f] == [w])
            for w in range(3)
            for c in range(3)
        )
        if 24 * peak <= 7 * denominator:
            break
    routes.update({f: [0, 1, 2] for f in shared})
    return routes


def job(base, source, ref, method, *, panel):
    if method in PROXIES:
        return proxy_job(base, None, ref, method, panel)
    if method not in PARTIAL:
        return baseline(base, source, ref, method, panel)
    values = {}

    def router():
        package = Path(sysconfig.get_path("platlib")) / panel[0]
        values.update({f: features((package / f).read_bytes()) for f in panel[1]})
        return route(values, method, panel)

    result = partial_trial(base, ref, method, panel, router)
    result["features"] = values
    return result


if __name__ == "__main__":
    panel, seed = PANELS[sys.argv[1]]
    main(
        Path(sys.argv[2]),
        panel=panel,
        methods=METHODS,
        seed=seed,
        run_job=partial(job, panel=panel),
    )
