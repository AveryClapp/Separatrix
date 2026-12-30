"""D83. Model ID-only calibration on the fixed D82 replay."""

import gzip
import io
import json
import sys
from contextlib import redirect_stdout
from importlib.metadata import version
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from .dependency import PANEL, ROOT, SOURCE, recorded
from .dependency_report import first
from .run import execute
from .stream_failure import HERE, archive, render

PINS = {**SOURCE, "python-dateutil": "2.9.0.post0", "six": "1.17.0"}


def measure():
    pins = {p: version(p) for p in PINS}
    if pins != PINS:
        raise ValueError("Source version drift")
    expected = recorded()["source"]["ids"]
    rows = []
    for _ in range(7):
        with TemporaryDirectory(dir=ROOT / "build") as tmp:
            base = Path(tmp)
            path = base / "ids.json"
            start = clock()
            ids = execute(base, PANEL, collect=True)
            path.write_text(json.dumps(ids, separators=(",", ":")))
            saved = clock()
            loaded = json.loads(path.read_text())
            end = clock()
            if ids != expected or loaded != expected:
                raise ValueError("ID drift")
            rows.append([saved - start, end - saved])
    return {"pins": pins, "ids": ids, "rows": rows}


def threshold(calibration, saving):
    return calibration // saving + 1 if saving > 0 else None


def report(data):
    rows = data["rows"]
    if (
        data["pins"] != PINS
        or data["ids"] != recorded()["source"]["ids"]
        or len(rows) != 7
        or any(
            len(r) != 2 or any(type(t) is not int or t <= 0 for t in r) for r in rows
        )
    ):
        raise ValueError("Invalid ID calibration")
    prior = archive()
    with redirect_stdout(io.StringIO()) as replay:
        render(prior)
    if replay.getvalue() != (HERE / "STREAM_FAILURE_RESULTS.md").read_text():
        raise ValueError("D82 replay drift")
    cost, read = map(median, zip(*rows))
    print("# D83 · modeled reuse of historical IDs")
    print(
        f"\nSeven source collections matched all {len(data['ids'])} IDs. Median collection and write took {cost / 1e6:.2f} ms. Median read took {read / 1e6:.2f} ms.\n"
    )
    print("| Metric | Net saving per use (ms) | First use (ms) | Break-even uses |")
    print("|:--|--:|--:|--:|")
    for label, fn in [("Detection", first), ("Completion", lambda t: t["wall_ns"])]:
        saving = (
            median(fn(r["bytes_first"]) - fn(r["hint"]) for r in prior["rows"]) - read
        )
        cold = cost + read + median(fn(r["hint"]) for r in prior["rows"])
        print(
            f"| {label} | {saving / 1e6:.2f} | {cold / 1e6:.2f} | {threshold(cost, saving) or 'never'} |"
        )


if __name__ == "__main__":
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
        if path.exists():
            raise FileExistsError(path)
        data = measure()
        with path.open("x") as f:
            json.dump(data, f, separators=(",", ":"))
    else:
        with gzip.open(HERE / "id_cost.json.gz", "rt") as f:
            data = json.load(f)
    report(data)
