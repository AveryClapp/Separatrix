"""D37. Activate selective splitting on the known groupby panel."""

import json
import sys
from importlib.metadata import version
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from .overhead import PANEL, ROOT, TARGET, history, recorded
from .replica import run_job

METHODS = ["median", "protocol_beam", "lpt", "selective"]


def measure(base):
    if version("python-dateutil") != "4.0.0" or any(
        version(p) != v for p, v in TARGET.items()
    ):
        raise ValueError("Target drift")
    data = recorded()
    source = history(data["source"], "protocol_us")
    ref = {k: data["target"][k] for k in ("ids", "outcomes")}
    rng = Random(2062)
    rows = []
    for i in range(7):
        methods = METHODS.copy()
        rng.shuffle(methods)
        rows.append({m: run_job(base, source, ref, m, PANEL) for m in methods})
        print(i, flush=True)
    return rows


if __name__ == "__main__":
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        rows = measure(Path(tmp))
    with Path(sys.argv[1]).open("x") as out:
        json.dump(rows, out, separators=(",", ":"))
        out.write("\n")
