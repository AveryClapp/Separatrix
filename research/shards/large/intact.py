"""D35. Compare whole-file timing controls against point routing on the same target."""

import json
import sys
from importlib.metadata import version
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from .frame import PANEL, ROOT, TARGET, rebuild, trial
from .frame_report import recorded
from .groupby import beam, routed_trial, whole

METHODS = ["bytes", "point", "lpt", "intact"]


def file_map(source, method):
    if method == "lpt":
        return whole(source, dispatch=0)
    return beam(source, dispatch=0, intact=True)


def measure(base):
    if version("python-dateutil") != "2.9.0.post0" or any(
        version(p) != v for p, v in TARGET.items()
    ):
        raise ValueError("Environment drift")
    start = clock()
    data = recorded()
    source = rebuild(data["source"])
    overhead = clock() - start
    ref = {k: data["target"][k] for k in ("ids", "outcomes")}
    rows = []
    rng = Random(2060)
    for i in range(7):
        methods = METHODS.copy()
        rng.shuffle(methods)
        row = {}
        for m in methods:
            if m in ("bytes", "point"):
                row[m] = trial(base, source, ref, m, PANEL)
            else:
                row[m] = routed_trial(
                    base,
                    source,
                    ref,
                    "static",
                    panel=PANEL,
                    router=lambda s, m=m: file_map(s, m),
                )
        rows.append(row)
        print(i, flush=True)
    return {"packages": TARGET, "history_ns": overhead, "rows": rows}


if __name__ == "__main__":
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        data = measure(Path(tmp))
    with Path(sys.argv[1]).open("x") as out:
        json.dump(data, out, separators=(",", ":"))
        out.write("\n")
