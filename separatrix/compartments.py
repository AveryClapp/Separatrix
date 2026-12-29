"""Exact interval planning for serial independent tasks. Costs share one time unit."""
from math import exp, isfinite, log, log2
from statistics import fmean
from dataclasses import dataclass


@dataclass(frozen=True)
class Plan:
    ends: tuple[int, ...]
    cost: float
    layout_bits: float
    mean_cost: float


def plan(masks, costs, fee, *, independent=False, temperature=1.0):
    """Minimize expected rerun + lookup cost and compute Gibbs layout entropy.

    Bit i denotes a changed task at zero-based position i. Each group ends at
    an exclusive index. Temperature controls the diagnostic, never cache hits.
    """
    n = len(costs)
    if not masks or not n or any(type(m) is not int or not 0 <= m < 1 << n for m in masks):
        raise ValueError("Require observed masks over the supplied tasks")
    if (any(not isfinite(x) or x < 0 for x in (*costs, fee, temperature))
            or not temperature):
        raise ValueError("Require finite nonnegative costs and positive temperature")
    quiet = [fmean(not m & (1 << i) for m in masks) for i in range(n)] if independent else []
    best = [(0., 0, n)] * (n+1)
    free = [0.] * (n+1)
    mean = [0.] * (n+1)
    # Suffix states hold the best cut, free energy and Gibbs mean. Normalize
    # at each suffix so probabilities remain stable even for expensive jobs.
    for i in reversed(range(n)):
        work, unchanged = 0., 1.
        options, states = [], []
        for j in range(i+1, n+1):
            work += costs[j-1]
            if independent:
                unchanged *= quiet[j-1]
            else:
                bits = (1 << j) - (1 << i)
                unchanged = sum(not m & bits for m in masks) / len(masks)
            charge = fee + work * (1-unchanged)
            options.append((charge + best[j][0], 1 + best[j][1], j))
            states.append((charge + free[j], charge + mean[j]))
        best[i] = min(options)
        minimum = min(f for f, _ in states)
        weights = [exp((minimum-f)/temperature) for f, _ in states]
        z = sum(weights)
        free[i] = minimum - temperature * log(z)
        mean[i] = sum(w*e for w, (_, e) in zip(weights, states))/z
    ends = []
    i = 0
    while i < n:
        i = best[i][2]
        ends.append(i)
    bits = (mean[0]-free[0]) * log2(exp(1)) / temperature
    return Plan(tuple(ends), best[0][0], max(0., bits), mean[0])
