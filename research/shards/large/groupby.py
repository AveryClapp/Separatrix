"""D30. Bounded search for three-worker file replication across timing scenarios."""

import json
import sys
from importlib.metadata import version
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from .forward import calibrate
from .inline import inline_trial
from .route import positions, routed_trial
from .run import GROUPBY_PANEL as PANEL
from .run import ROOT, execute

METHODS = ["cyclic", "median", "whole", "beam"]
SOURCE = {"pandas": "2.3.2", "numpy": "2.3.1"}
TARGET = {"pandas": "2.3.3", "numpy": "2.3.1"}


def files(source, dispatch=50):
    """Return observed dispatch-adjusted costs and collection charges by file."""
    groups = positions(source["ids"])
    return {
        f: (
            tuple(
                sum(s["us"][i] + dispatch for i in indices) for s in source["samples"]
            ),
            50 * len(indices),
        )
        for f, indices in groups.items()
    }


def whole(source, *, dispatch=50):
    costs = {f: median(x) + setup for f, (x, setup) in files(source, dispatch).items()}
    loads = [0] * 3
    routes = {}
    for f in sorted(costs, key=lambda f: -costs[f]):
        w = loads.index(min(loads))
        routes[f] = [w]
        loads[w] += costs[f]
    return routes


def beam(source, width=32, *, dispatch=50, intact=False):
    """Keep bounded, permutation-distinct states under the D28 cost model."""
    costs = files(source, dispatch)
    if not costs or width < 1:
        raise ValueError("Missing files or search width")
    order = sorted(costs, key=lambda f: -max(costs[f][0]))
    empty = (0,) * len(source["samples"])
    states = [((empty, empty, empty), ())]
    for f in order:
        times, setup = costs[f]
        moves = []
        for mask in (1, 2, 4) if intact else range(1, 8):
            active = [i for i in range(3) if mask & (1 << i)]
            delta = tuple(6 * t // len(active) + 6 * setup for t in times)
            moves.append((mask, active, delta))
        unique = {}
        for loads, path in states:
            for mask, active, delta in moves:
                new = list(loads)
                for i in active:
                    new[i] = tuple(x + y for x, y in zip(loads[i], delta))
                if f == order[-1] and empty in new:
                    continue
                canonical = tuple(sorted(new))
                candidate = path + (mask,)
                if canonical not in unique or candidate < unique[canonical][1]:
                    unique[canonical] = (tuple(new), candidate)

        def rank(state):
            loads, path = state
            return max(map(max, loads)), sum(x * x for v in loads for x in v), path

        states = sorted(unique.values(), key=rank)[:width]
    return {
        f: [w for w in range(3) if m & (1 << w)] for f, m in zip(order, states[0][1])
    }


def measure(base, source):
    start = clock()
    oracle = execute(base, PANEL)
    elapsed = clock() - start
    ref = {"ids": oracle.pop("ids"), "outcomes": oracle.pop("outcomes")}
    source = {
        "ids": source["ids"],
        "samples": [{"us": s["us"]} for s in source["samples"]],
    }
    rng = Random(2055)
    rows = []
    print(len(ref["ids"]), elapsed / 1e9, flush=True)
    for i in range(7):
        methods = METHODS.copy()
        rng.shuffle(methods)
        row = {}
        for m in methods:
            if m in ("cyclic", "median"):
                row[m] = inline_trial(base, source, ref, m, PANEL)
            else:
                router, policy = (whole, "static") if m == "whole" else (beam, "robust")
                row[m] = routed_trial(
                    base, source, ref, policy, panel=PANEL, router=router
                )
        rows.append(row)
        print(i, flush=True)
    return {**ref, "oracle": oracle, "oracle_ns": elapsed, "rows": rows}


def main(folder):
    packages = {p: version(p) for p in SOURCE}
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
