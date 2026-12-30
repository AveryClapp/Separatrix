"""D158. Reserve a whole file and balance the three private assignments."""

from fractions import Fraction
from itertools import permutations

RESERVED = "tests/base/test_unique.py"


def place(profile, order, striped, method, reserved=RESERVED):
    if method not in ("anchor", "front") or reserved not in order or len(order) < 4:
        raise ValueError("Invalid reservation")
    rest = [name for name in order if name != reserved]
    if method == "front":
        return [reserved, *rest], False
    striped = striped and order[0] != reserved
    leader = rest.pop(0) if striped else None
    private = [reserved, *rest[:2]]

    def score(perm):
        worst = Fraction()
        for observed in (False, True):

            def setup(name, observed=observed):
                n, c = profile[name][:2]
                return min(c, 500 * n) if observed else 50 * n

            loads = [sum(profile[name][2:4]) + setup(name) for name in perm]
            if leader:
                for w, stripe in enumerate(profile[leader][4:]):
                    loads[w] += stripe + setup(leader)
            if sum(loads):
                worst = max(worst, Fraction(max(loads), sum(loads)))
        return worst

    best = min(permutations(private), key=score)
    return ([leader] if leader else []) + list(best) + rest[2:], striped


def worker(files, shared, reserved):
    if reserved is None:
        return None
    offset = int(shared)
    if reserved not in files[offset : offset + 3]:
        raise ValueError("Reservation is not private")
    return files.index(reserved) - offset
