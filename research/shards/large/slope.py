"""D72–73. Fit overhead from prior workers without target collection."""

from fractions import Fraction
from itertools import combinations
from statistics import median

from .crossing import improve
from .route import positions, routed_trial
from .series import size_route

POLICIES = ("fixed50", "fitted", "robust")
METHODS = ["cyclic", "median", "lpt", "lpt_one", "delta", *POLICIES]


def estimate(jobs):
    slopes = []
    for job in jobs:
        workers = []
        for run in job["runs"]:
            times = run["protocol_us"]
            residual = run["process_ns"] - run["plan_ns"] - 1000 * sum(times)
            workers.append((len(times), residual))
        for (a, x), (b, y) in combinations(workers, 2):
            if abs(a - b) >= 100:
                slopes.append(Fraction(x - y, 1000 * (a - b)))
    return min(500, max(0, round(median(slopes)))) if slopes else 50


def placement(source, jobs, method):
    if method not in POLICIES:
        raise ValueError("Unknown slope method")
    rate = 50 if method == "fixed50" else estimate(jobs)
    endpoints = sorted((rate, 50)) if method == "robust" else (rate, rate)
    groups = positions(source["ids"])
    times = source["samples"][0]["us"]
    if len(groups) < 3 or len(times) != len(source["ids"]) or min(times) < 0:
        raise ValueError("Invalid overhead history")
    totals = {f: sum(times[i] for i in g) for f, g in groups.items()}
    weights = {f: v + rate * len(groups[f]) for f, v in totals.items()}
    costs = {
        f: tuple(v + r * len(groups[f]) for r in endpoints) for f, v in totals.items()
    }
    initial = size_route(weights, ("", list(groups)))
    return improve(initial, costs, dict.fromkeys(groups, 0))


def trial(base, pairs, source, ref, method, panel):
    def router(_):
        return placement(source, [p["source"]["jobs"][0] for p in pairs], method)

    return routed_trial(base, None, ref, "static", panel=panel, router=router)
