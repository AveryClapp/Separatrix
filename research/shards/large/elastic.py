"""Minimize worst normalized load bounds across setup scenarios."""

from fractions import Fraction


def width(profile, leader):
    n, _, *residues = profile[leader]
    stripes = [(sum(residues[:2]),), residues[:2], residues[2:]]
    scores = {k: Fraction() for k in range(1, min(3, n) + 1)}
    for model in range(3):
        setup = {
            f: (50 * count, min(c, 500 * count), c)[model]
            for f, (count, c, *_) in profile.items()
        }
        costs = {f: sum(row[2:4]) + setup[f] for f, row in profile.items()}
        total = sum(costs.values())
        if not total:
            continue
        other = max(v for f, v in costs.items() if f != leader)
        for k, previous in scores.items():
            peak = max(other, max(stripes[k - 1]) + setup[leader])
            work = total + (k - 1) * setup[leader]
            scores[k] = max(previous, Fraction(max(3 * peak, work), 3 * total))
    return min(scores, key=scores.get)
