"""D43. Cold file routing under uncertainty over source-size proxies."""

import sys
import sysconfig
import zlib
from math import prod
from pathlib import Path

from .frame import main
from .pool import placement
from .replica import METHODS as CONTROLS
from .replica import routed_trial, run_job
from .run import RESHAPE_PANEL as PANEL
from .series import size_route

COLD = ("compressed", "blend", "minimax")
METHODS = [*CONTROLS, "robust", *COLD]


def features(raw, *, compressed_only=False):
    values = [len(raw), len(zlib.compress(raw, level=1))]
    if not compressed_only:
        values.append(1 + raw.count(b"def test_") + raw.count(b".parametrize"))
    return values


def route(values, method, panel=PANEL):
    names = panel[1]
    width = 2 if method == "compressed" else 3
    if (
        method not in COLD
        or len(names) < 3
        or set(values) != set(names)
        or any(
            len(v) != width or any(type(x) is not int or x <= 0 for x in v)
            for v in values.values()
        )
    ):
        raise ValueError("Invalid proxy inputs")
    if method == "compressed":
        return size_route({f: v[1] for f, v in values.items()}, panel)
    totals = list(map(sum, zip(*values.values())))
    # Clear denominators exactly so proportional columns and ties stay equal.
    factors = [prod(totals) // t for t in totals]
    shares = {f: tuple(x * k for x, k in zip(v, factors)) for f, v in values.items()}
    if method == "blend":
        return size_route({f: sum(v) for f, v in shares.items()}, panel)
    loads = [(0,) * width] * 3
    result = {}
    for f in sorted(names, key=lambda f: -max(shares[f])):
        options = [tuple(x + y for x, y in zip(load, shares[f])) for load in loads]
        worker = min(range(3), key=lambda w: (max(options[w]), sum(options[w]), w))
        loads[worker] = options[worker]
        result[f] = [worker]
    return result


def job(base, source, ref, method, panel=PANEL):
    if method == "robust":
        return routed_trial(base, source, ref, "static", panel=panel, router=placement)
    if method not in COLD:
        return run_job(base, source, ref, method, panel)
    values = {}

    def router(_):
        root = Path(sysconfig.get_path("platlib")) / panel[0]
        for f in panel[1]:
            values[f] = features(
                (root / f).read_bytes(), compressed_only=method == "compressed"
            )
        return route(values, method, panel)

    result = routed_trial(base, None, ref, "static", panel=panel, router=router)
    result["features"] = values
    return result


if __name__ == "__main__":
    main(Path(sys.argv[1]), panel=PANEL, methods=METHODS, seed=2068, run_job=job)
