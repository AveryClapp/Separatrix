"""Unit-time admission under a common uncertain slots-per-import ratio."""

from fractions import Fraction
from heapq import heappop, heappush

from .import_cache import POPCOUNT

METHODS = ("merge", "point", "robust", "regret")
RATES = (7, 6, 5, 4)


def schedule(entries, prior, selected, method):
    if method not in METHODS or sorted(prior) != sorted(entries):
        raise ValueError("Invalid deadline inputs")
    eligible = set(selected)
    if not eligible <= entries.keys() or len(eligible) != len(selected):
        raise ValueError("Invalid deadline selection")
    queue = [name for name in prior if name in eligible]
    if method == "merge":
        return queue, len(queue)
    jobs = {
        name: (rank, entries[name][0] * max(1, POPCOUNT[entries[name][2]]))
        for rank, name in enumerate(prior, 1)
        if name in eligible
    }
    if method == "regret":
        return choose(jobs)[0]
    return prefix(jobs, 4 if method == "robust" else 6)


def prefix(jobs, rate):
    heap = []
    for name, (rank, value) in jobs.items():
        heappush(heap, (value, -rank, name))
        if len(heap) > rank * rate // 10:
            heappop(heap)
    keep = {name for _, _, name in heap}
    return sorted(jobs, key=lambda name: name not in keep), len(keep)


def choose(jobs):
    """Input insertion order is chronological. Rates are in tenths."""
    candidates = {0: (list(jobs), len(jobs))}
    optimum = {}
    for rate in RATES:
        plan, n = prefix(jobs, rate)
        candidates[rate] = (plan, n)
        optimum[rate] = sum(jobs[name][1] for name in plan[:n])

    scores = {}
    for label, (plan, _) in candidates.items():
        ratios = []
        for rate, bound in optimum.items():
            if bound:
                saved = sum(
                    jobs[name][1]
                    for i, name in enumerate(plan, 1)
                    if i * 10 <= jobs[name][0] * rate
                )
                ratios.append(Fraction(saved, bound))
        scores[label] = min(ratios, default=Fraction(1))
    best = max(scores, key=scores.get)
    return candidates[best], best, scores


def batches(plan, boundary):
    if not 0 <= boundary <= len(plan):
        raise ValueError("Invalid deadline boundary")
    for group in (plan[:boundary], plan[boundary:]):
        for start in range(0, len(group), 16):
            yield group[start : start + 16]
