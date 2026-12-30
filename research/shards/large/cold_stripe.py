"""D77. Minimize exposure to a single-file shock without timing history."""

import sysconfig
from math import prod
from pathlib import Path

from . import slack
from .entropy import features
from .route import routed_trial
from .series import size_route

STATIC = ("static_single", "static_slack", "minimax_stripes")
COLD = ("single", "slack", *STATIC)
METHODS = ["cyclic", "median", "adaptive", *COLD]


def score(routes, weights):
    """Return 12 times worst worker cost in common units."""
    worst = 0
    for w in range(3):
        for c in range(3):
            load = peak = 0
            for f, owners in routes.items():
                if w in owners:
                    value = weights[f][c]
                    work = 12 * value // len(owners)
                    load += work + 3 * value
                    peak = max(peak, work)
            worst = max(worst, load + 2 * peak)
    return worst


def route(values, method, panel):
    if method != "minimax_stripes":
        return slack.route(values, method.removeprefix("static_"), panel)
    package, names = panel
    if (
        len(names) < 3
        or set(names) != set(values)
        or any(
            len(v) != 3 or any(type(x) is not int or x <= 0 for x in v)
            for v in values.values()
        )
    ):
        raise ValueError("Invalid cold features")
    totals = list(map(sum, zip(*values.values())))
    factors = [prod(totals) // x for x in totals]
    weights = {f: [a * b for a, b in zip(v, factors)] for f, v in values.items()}
    order = sorted(names, key=lambda f: -max(weights[f]))
    sizes = {f: sum(v) for f, v in weights.items()}

    def candidate(n):
        shared = {f: [0, 1, 2] for f in order[:n]}
        private = [f for f in names if f not in shared]
        return {**shared, **size_route(sizes, (package, private))}

    return min(map(candidate, range(len(names) - 2)), key=lambda r: score(r, weights))


def job(base, ref, method, panel):
    if method not in STATIC:
        return slack.job(base, None, ref, method, panel=panel)
    values = {}

    def router(_):
        root = Path(sysconfig.get_path("platlib")) / panel[0]
        for f in panel[1]:
            values[f] = features((root / f).read_bytes())
        return route(values, method, panel)

    result = routed_trial(base, None, ref, "static", panel=panel, router=router)
    result["features"] = values
    return result
