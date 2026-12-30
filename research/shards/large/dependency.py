"""D33. Known dateutil compatibility failures on the D32R source suite."""

import json
import sys
from copy import deepcopy
from importlib.metadata import version
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from .series import (
    PANEL,
    ROOT,
    SOURCE,
    history,
    inline_trial,
    protocol_route,
    routed_trial,
)
from .series_report import recorded

METHODS = ["median", "median_first", "protocol_beam", "protocol_beam_first"]
ROOT_ID = "tests/series/methods/"
FAILURES = {
    ROOT_ID
    + "test_describe.py::TestSeriesDescribe::test_describe_with_tz['dateutil/"
    + tz
    + "']"
    for tz in ("US/Pacific", "Asia/Singapore")
}
FAILURES.add(
    ROOT_ID
    + "test_fillna.py::TestSeriesFillNA::test_fillna_datetime64_with_timezone_tzinfo"
)
PINS = {**SOURCE, "python-dateutil": "4.0.0", "six": "1.17.0"}


def reference(source):
    ref = {k: deepcopy(source[k]) for k in ("ids", "outcomes")}
    for n in FAILURES:
        phases = ref["outcomes"][ref["ids"].index(n)]
        phases[phases.index(["call", "passed", False])] = ["call", "failed", False]
    return ref


def measure(base, *, methods=METHODS, seed=2058, extra=None):
    if any(version(p) != v for p, v in PINS.items()):
        raise ValueError("Dependency drift")
    start = clock()
    source = recorded()["source"]
    profiles = history(source, "protocol_us")
    load_ns = clock() - start
    ref = reference(source)
    rng = Random(seed)
    rows = []
    for i in range(7):
        order = methods.copy()
        rng.shuffle(order)
        row = {}
        for m in order:
            priority = "dateutil" if m.endswith("_first") else None
            if m not in METHODS:
                row[m] = extra(base, profiles, ref, m, priority)
            elif m.startswith("median"):
                row[m] = inline_trial(
                    base,
                    profiles,
                    ref,
                    "median",
                    PANEL,
                    priority=priority,
                    feedback=True,
                )
            else:
                row[m] = routed_trial(
                    base,
                    profiles,
                    ref,
                    "protocol_beam",
                    panel=PANEL,
                    router=protocol_route,
                    priority=priority,
                    feedback=True,
                )
        rows.append(row)
        print(i, flush=True)
    data = {"versions": PINS, "rows": rows}
    if extra:
        data["load_ns"] = load_ns
    return data


if __name__ == "__main__":
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        data = measure(Path(tmp))
    with Path(sys.argv[1]).open("x") as out:
        json.dump(data, out, separators=(",", ":"))
        out.write("\n")
