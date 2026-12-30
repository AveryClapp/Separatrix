"""Observe the first file of each worker while claims remain live."""

from pathlib import Path

from . import pilot

RATES = {"cautious": 32, "scout": 64}
STUDIES = {
    "scout_stress": ("pilot_stress", 2113),
    "scout_scipy": ("flow", 2114),
    "scout_array": (None, 2115),
}
METHODS = [
    "median",
    "adaptive",
    "stream_bytes",
    "stream_bytes_top",
    "pilot",
    "cautious",
    "scout",
]


def split(count, rule):
    rate, size = rule
    if type(count) is not int or count <= 0 or rate not in RATES.values() or size <= 0:
        raise ValueError("Invalid scout inputs")
    return 3 * rate * count > size


def logs(base):
    return [f"{base}.{w}" for w in range(3)]


def observe(base, *, block):
    paths = logs(base)
    if not block and not all(Path(p + ".count").exists() for p in paths):
        return None
    return [pilot.receive(p) for p in paths]


def ownership(files, groups, rule, run, worker, claimed):
    counts = [len(groups[f]) for f in files[:3]]
    transition = run["transition"]
    if (
        run["counts"] != counts
        or any(type(n) is not int for n in run["counts"])
        or type(transition) is not int
        or not 0 <= transition <= len(claimed)
        or not 0 < run["wait_ns"] < run["plan_ns"]
    ):
        raise ValueError("Scout observation drift")
    shared = {f for f, n in zip(files, counts) if split(n, rule)}
    replicas = [f for f in files[:3] if f != files[worker] and f in shared]
    return [
        files[worker],
        *claimed[:transition],
        *replicas,
        *claimed[transition:],
    ], shared
