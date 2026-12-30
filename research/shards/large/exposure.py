"""D139. Source-only exposure rates for the dateutil regression replay."""

from fractions import Fraction

from .route import positions

METHODS = ("count", "point", "upper")


def summary(ids, profile):
    groups = positions(ids)
    if groups.keys() != profile.keys() or any(
        len(groups[f]) != profile[f][0] for f in profile
    ):
        raise ValueError("Exposure population drift")
    return {
        f: [*row, sum("dateutil" in ids[i] for i in groups[f])]
        for f, row in profile.items()
    }


def dispatch(profile, method):
    if method not in METHODS:
        raise ValueError("Unknown exposure policy")

    def key(name):
        n, c, a, b, x, y, z, hits = profile[name]
        total = a + b
        if (
            any(type(v) is not int or v < 0 for v in profile[name])
            or n == 0
            or hits > n
            or total != x + y + z
        ):
            raise ValueError("Invalid exposure profile")
        setup = 50 * n
        work = total + setup
        score = hits
        if method != "count":
            if method == "upper":
                setup = max(setup, min(c, 500 * n))
                setup += max(2 * max(a, b), 3 * max(x, y, z)) - total
            score = Fraction(hits * n, setup * n + hits * total)
        return -score, -work

    return sorted(profile, key=key), False
