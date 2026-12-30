"""D31. Repeat D30 with whole protocol measurements in placement."""

import json
import sys
from importlib.metadata import version
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from .groupby import PANEL, ROOT, TARGET, beam, inline_trial, routed_trial
from .groupby_report import recorded

METHODS = ["cyclic", "beam", "median", "protocol_beam"]


def history(source, field):
    return {
        "ids": source["ids"],
        "samples": [{"us": s[field]} for s in source["samples"]],
    }


def protocol_route(source):
    return beam(source, dispatch=0)


def measure(base):
    if any(version(p) != v for p, v in TARGET.items()):
        raise ValueError("Target drift")
    data = recorded()
    ref = {k: data["target"][k] for k in ("ids", "outcomes")}
    phases = history(data["source"], "us")
    protocols = history(data["source"], "protocol_us")
    rows = []
    rng = Random(2056)
    for i in range(7):
        methods = METHODS.copy()
        rng.shuffle(methods)
        row = {}
        for m in methods:
            if m in ("cyclic", "median"):
                row[m] = inline_trial(base, protocols, ref, m, PANEL)
            elif m == "beam":
                row[m] = routed_trial(
                    base, phases, ref, "robust", panel=PANEL, router=beam
                )
            else:
                row[m] = routed_trial(
                    base, protocols, ref, m, panel=PANEL, router=protocol_route
                )
        rows.append(row)
        print(i, flush=True)
    return rows


if __name__ == "__main__":
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        rows = measure(Path(tmp))
    with Path(sys.argv[1]).open("x") as out:
        json.dump(rows, out, separators=(",", ":"))
        out.write("\n")
