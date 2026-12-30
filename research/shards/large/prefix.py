"""D74. Bound full work while moving dependency matches earlier."""

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from .crossing import neighbors
from .replay import METHODS as CONTROLS
from .replay import PANEL, ROOT, measure, placement, routed_trial
from .replay import extra as baseline
from .route import positions

METHODS = [*CONTROLS, "prefix", "prefix_first"]


def costs(source, dependency):
    if not dependency:
        raise ValueError("Missing dependency")
    groups = positions(source["ids"])
    samples = [s["us"] for s in source["samples"]]
    if (
        len(groups) < 3
        or not samples
        or any(len(s) != len(source["ids"]) or min(s) < 0 for s in samples)
    ):
        raise ValueError("Invalid history")
    result = {}
    for f, indices in groups.items():
        matches = [i for i in indices if dependency in source["ids"][i]]
        setup = 50 * len(indices)
        result[f] = (
            len(matches),
            [setup + sum(s[i] for i in matches) for s in samples],
            [setup + sum(s[i] for i in indices) for s in samples],
        )
    return result


def objective(routes, work):
    width = len(next(iter(work.values()))[1])
    loads = [[0] * (2 * width) for _ in range(3)]
    hits = [0] * 3
    for f, (w,) in routes.items():
        count, early, full = work[f]
        hits[w] += count
        for k, v in enumerate(early + full):
            loads[w][k] += v
    return (
        max((max(v[:width]) for v, n in zip(loads, hits) if n), default=0),
        max(max(v[width:]) for v in loads),
    )


def prefix(source, dependency="dateutil"):
    work = costs(source, dependency)
    initial = placement(source)
    if not any(v[0] for v in work.values()):
        return initial
    current = {f: initial[f] for f in work}
    best = objective(current, work)
    cap = 105 * best[1]
    for _ in range(4):
        choice = current
        for candidate in neighbors(current):
            score = objective(candidate, work)
            if score < best and 100 * score[1] <= cap:
                best = score
                choice = candidate
        if choice is current:
            break
        current = choice
    return current


def extra(base, profiles, ref, method, priority):
    if method in CONTROLS:
        return baseline(base, profiles, ref, method, priority)
    return routed_trial(
        base,
        profiles,
        ref,
        "static",
        panel=PANEL,
        router=prefix,
        priority=priority,
        feedback=True,
    )


if __name__ == "__main__":
    path = Path(sys.argv[1])
    if path.exists():
        raise FileExistsError(path)
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        data = measure(Path(tmp), methods=METHODS, seed=2099, extra=extra)
    with path.open("x") as out:
        json.dump(data, out, separators=(",", ":"))
