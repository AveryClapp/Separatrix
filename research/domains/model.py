"""Held-out partition costs and exploratory finite-temperature diagnostics in ms."""
from collections import Counter
from math import exp, log2, prod
from statistics import median

from research.speed.partition import optimal


def entropy(samples):
    n = len(samples)
    return -sum((v/n)*log2(v/n) for v in Counter(samples).values())


def intervals(masks, times, independent=False):
    work = {}
    for i in range(len(times)):
        for j in range(i+1, len(times)+1):
            group = (1 << j) - (1 << i)
            if independent:
                miss = 1 - prod(sum(not (m & (1 << k)) for m in masks)/len(masks)
                                for k in range(i, j))
            else:
                miss = sum(bool(m & group) for m in masks)/len(masks)
            work[i, j] = miss * sum(times[i:j])
    return work


def energy(work, cuts, fee):
    return sum(work[i, j] + fee for i, j in zip((0,)+cuts, cuts))


def thermal(work, n, fee, temperature=1.0):
    """Enumerate the 2^(n-1) layouts, subtract minimum energy for stability."""
    if temperature <= 0 or not 1 <= n <= 16:
        raise ValueError("Exploratory enumeration requires positive temperature and 1–16 slots")
    layouts = [tuple(i+1 for i in range(n-1) if mask & (1 << i)) + (n,)
               for mask in range(1 << (n-1))]
    costs = [energy(work, cuts, fee) for cuts in layouts]
    minimum = min(costs)
    weights = [exp((minimum-c)/temperature) for c in costs]
    z = sum(weights)
    mean = sum(c*w for c, w in zip(costs, weights))/z
    return dict(minimum=minimum, mean=mean,
                bits=-sum(w/z*log2(w/z) for w in weights if w/z > 0))


def analyze(masks, rows):
    from .run import NAMES
    n = len(NAMES)
    times = [median(r["runs"]["full"]["executed"][name] for r in rows
                    if r["index"] == -1)/1e6 for name in NAMES]
    train, test = masks[:100], masks[100:]
    joint = intervals(train, times)
    independent = intervals(train, times, True)
    held = intervals(test, times)
    marginal = sum(entropy([bool(m & (1 << i)) for m in train]) for i in range(n))
    charges = {}
    for fee in (0, 1, 10, 100):
        oracle, cuts = optimal(held, n, fee)
        layouts = dict(whole=(n,), single=tuple(range(1, n+1)),
                       independent=optimal(independent, n, fee)[1],
                       joint=optimal(joint, n, fee)[1], oracle=cuts)
        charges[fee] = dict(oracle_ms=oracle, ends=layouts,
                            ratios={k: energy(held, v, fee)/oracle for k, v in layouts.items()},
                            thermal=thermal(joint, n, fee))
    return dict(marginal=marginal, joint=entropy(train), fees=charges)
