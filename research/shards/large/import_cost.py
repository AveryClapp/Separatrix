"""Estimate a conservative minimum module size from the D129 paired traces."""

from fractions import Fraction


def crossover(row):
    entries = row["entries"]
    small, full = (row["targets"][f"live_{rule}"] for rule in ("large", "full"))
    extra = set(full["linked"]) - set(small["linked"])
    size = sum(entries[name][0] for name in extra)
    restore = full["restore_ns"] - small["restore_ns"]
    saved = small["job"]["wall_ns"] - full["job"]["wall_ns"]
    if not set(small["linked"]) < set(full["linked"]) or min(size, restore, saved) <= 0:
        raise ValueError("Nonpositive or incomparable cache increment")
    return Fraction(restore * size, len(extra) * saved)


def fit(rows):
    if len(rows) != 7:
        raise ValueError("Expected seven D129 blocks")
    return [crossover(row) for row in rows]
