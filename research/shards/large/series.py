"""D32R. Transfer D31 to Series methods with byte and median-only controls."""

import json
import sys
import sysconfig
from importlib.metadata import version
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from .groupby import (
    ROOT,
    SOURCE,
    TARGET,
    beam,
    calibrate,
    execute,
    inline_trial,
    routed_trial,
)
from .overhead import history, protocol_route
from .run import SERIES_PANEL as PANEL

METHODS = ["cyclic", "bytes", "median", "point", "protocol_beam"]


def size_route(sizes, panel=PANEL):
    loads = [0] * 3
    routes = {}
    for f in sorted(panel[1], key=lambda f: -sizes[f]):
        w = loads.index(min(loads))
        routes[f] = [w]
        loads[w] += sizes[f]
    return routes


def point(source):
    costs = [median(v) for v in zip(*(s["us"] for s in source["samples"]))]
    return beam({"ids": source["ids"], "samples": [{"us": costs}]}, dispatch=0)


def trial(base, source, ref, m, panel=PANEL, *, protocol=False):
    if m in ("cyclic", "median"):
        return inline_trial(base, source, ref, m, panel)
    if m == "bytes":
        sizes = {}

        def router(_):
            package = Path(sysconfig.get_path("platlib")) / "pandas"
            sizes.update({f: (package / f).stat().st_size for f in panel[1]})
            return size_route(sizes, panel)

        result = routed_trial(
            base, None, ref, "static", panel=panel, router=router, protocol=protocol
        )
        result["sizes"] = sizes
        return result
    return routed_trial(
        base,
        source,
        ref,
        m,
        panel=panel,
        router=point if m == "point" else protocol_route,
    )


def measure(base, source):
    start = clock()
    oracle = execute(base, PANEL)
    elapsed = clock() - start
    ref = {"ids": oracle.pop("ids"), "outcomes": oracle.pop("outcomes")}
    protocols = history(source, "protocol_us")
    rng = Random(2057)
    rows = []
    print(len(ref["ids"]), elapsed / 1e9, flush=True)
    for i in range(7):
        methods = METHODS.copy()
        rng.shuffle(methods)
        rows.append({m: trial(base, protocols, ref, m) for m in methods})
        print(i, flush=True)
    return {**ref, "oracle": oracle, "oracle_ns": elapsed, "rows": rows}


def main(folder):
    packages = {p: version(p) for p in SOURCE}
    if version("python-dateutil") != "2.9.0.post0":
        raise ValueError("Dependency drift")
    folder.mkdir(exist_ok=True)
    path = folder / "source.json"
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        if packages == SOURCE:
            result = calibrate(Path(tmp), PANEL)
        elif packages == TARGET:
            result = measure(Path(tmp), json.loads(path.read_text()))
            path = folder / "target.json"
        else:
            raise ValueError("Version drift")
    with path.open("x") as out:
        json.dump({"packages": packages, **result}, out, separators=(",", ":"))
        out.write("\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
