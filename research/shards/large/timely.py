"""Unit-time admission under a common uncertain slots-per-import ratio."""

from heapq import heappop, heappush

from .import_cache import POPCOUNT

METHODS = ("merge", "point", "robust")


def schedule(entries, prior, selected, method):
    if method not in METHODS or sorted(prior) != sorted(entries):
        raise ValueError("Invalid deadline inputs")
    eligible = set(selected)
    if not eligible <= entries.keys() or len(eligible) != len(selected):
        raise ValueError("Invalid deadline selection")
    queue = [name for name in prior if name in eligible]
    if method == "merge":
        return queue, len(queue)
    numerator = 2 if method == "robust" else 3
    heap = []
    for rank, name in enumerate(prior, 1):
        if name not in eligible:
            continue
        size, _, mask = entries[name]
        value = size * max(1, POPCOUNT[mask])
        heappush(heap, (value, -rank, name))
        if len(heap) > rank * numerator // 5:
            heappop(heap)
    keep = {name for _, _, name in heap}
    return sorted(queue, key=lambda name: name not in keep), len(keep)


def batches(plan, boundary):
    if not 0 <= boundary <= len(plan):
        raise ValueError("Invalid deadline boundary")
    for group in (plan[:boundary], plan[boundary:]):
        for start in range(0, len(group), 16):
            yield group[start : start + 16]
