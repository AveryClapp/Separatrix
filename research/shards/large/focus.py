"""D60. Reserve collection capacity for files naming a changed dependency."""

import json
import sys
import sysconfig
from pathlib import Path
from tempfile import TemporaryDirectory

from .entropy import features
from .expansion import estimate, placement
from .replay import METHODS as CONTROLS
from .replay import PANEL, ROOT, measure, routed_trial, size_route
from .replay import extra as baseline

COLD = ("expanded_first", "focus", "focus_first")
METHODS = [*CONTROLS, *COLD]


def focus(sizes, matches, panel=PANEL):
    names = panel[1]
    if (
        set(sizes) != set(names)
        or len(names) < 3
        or any(type(n) is not int or n <= 0 for n in sizes.values())
        or matches != [f for f in names if f in matches]
    ):
        raise ValueError("Invalid focus inputs")
    total = sum(sizes.values())
    initial = sum(sizes[f] for f in matches)
    if not matches or len(names) - len(matches) < 2 or 3 * initial > total:
        return size_route(sizes, panel)
    loads = [initial, 0, 0]
    routes = {f: [0] for f in matches}
    for f in sorted(names, key=lambda f: -sizes[f]):
        if f in routes:
            continue
        eligible = range(3) if 6 * (loads[0] + sizes[f]) <= total else (1, 2)
        worker = min(eligible, key=loads.__getitem__)
        loads[worker] += sizes[f]
        routes[f] = [worker]
    return routes


def extra(base, profiles, ref, method, priority):
    if method not in COLD:
        return baseline(base, profiles, ref, method, priority)
    evidence = {}

    def router(_):
        root = Path(sysconfig.get_path("platlib")) / PANEL[0]
        raw = {f: (root / f).read_bytes() for f in PANEL[1]}
        if method == "expanded_first":
            evidence["features"] = {
                f: [*features(v), estimate(v)] for f, v in raw.items()
            }
            return placement(evidence["features"], "expanded", PANEL)
        evidence["sizes"] = {f: len(v) for f, v in raw.items()}
        evidence["matches"] = [f for f, v in raw.items() if b"dateutil" in v]
        return focus(evidence["sizes"], evidence["matches"])

    result = routed_trial(
        base,
        None,
        ref,
        "static",
        panel=PANEL,
        router=router,
        priority=priority,
        feedback=True,
    )
    return {**result, **evidence}


if __name__ == "__main__":
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        data = measure(Path(tmp), methods=METHODS, seed=2085, extra=extra)
    with Path(sys.argv[1]).open("x") as out:
        json.dump(data, out, separators=(",", ":"))
        out.write("\n")
