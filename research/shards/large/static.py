"""D29. Compare a fixed file map and cyclic splitting to learned routing."""

import json
import sys
from importlib.metadata import version
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from .route import (
    NDIMAGE_PANEL,
    ROOT,
    TARGET,
    inline_trial,
    reconstruct,
    recorded,
    routed_trial,
)
from .route_report import archive

METHODS = ["cyclic", "static", "routed"]


def measure(base):
    if any(version(p) != v for p, v in TARGET.items()):
        raise ValueError("Target drift")
    oracle = archive()
    ref = {k: oracle[k] for k in ("ids", "outcomes")}
    start = clock()
    source = reconstruct(recorded())
    overhead = clock() - start
    rng = Random(2054)
    rows = []
    for i in range(7):
        methods = METHODS.copy()
        rng.shuffle(methods)
        row = {}
        for m in methods:
            if m == "cyclic":
                row[m] = inline_trial(base, None, ref, m, NDIMAGE_PANEL)
            else:
                row[m] = routed_trial(base, source if m == "routed" else None, ref, m)
        rows.append(row)
        print(i, flush=True)
    return {"packages": TARGET, "overhead_ns": overhead, "rows": rows}


if __name__ == "__main__":
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        data = measure(Path(tmp))
    with Path(sys.argv[1]).open("x") as out:
        json.dump(data, out, separators=(",", ":"))
        out.write("\n")
