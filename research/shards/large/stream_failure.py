"""D82. Replay the three known failures with collection-time dispatch."""

import gzip
import json
import sys
from functools import partial
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from . import stream
from .prefix import PANEL, ROOT, measure, prefix
from .prefix import extra as baseline
from .replay_report import HERE, history, recorded
from .replay_report import render as report

DISPATCH = ["dispatch", "local", "hint"]
METHODS = ["median", "median_first", "bytes", "bytes_first", "prefix_first", *DISPATCH]
SEED = 2107


def extra(base, profiles, ref, method, priority):
    if method not in DISPATCH:
        return baseline(base, profiles, ref, method, priority)
    return stream.trial(
        base,
        ref,
        "stream_bytes",
        PANEL,
        feedback=True,
        priority=None if method == "dispatch" else "dateutil",
        prior=profiles["ids"] if method == "hint" else None,
    )


def replay(source, ids, t, *, method, sizes):
    if (
        t["features"] != {f: [n] for f, n in sizes.items()}
        or not 0 < t["route_ns"] < t["publish_ns"]
    ):
        raise ValueError("Invalid dispatch cost or sizes")
    files = stream.order(PANEL, t["features"], "stream_bytes")
    if method == "hint":
        files = stream.prioritize(files, source["ids"], "dateutil")
    return stream.replay(
        ids,
        files,
        False,
        t["trace"],
        t["runs"],
        priority=None if method == "dispatch" else "dateutil",
    )


def render(data):
    source = history(recorded()["source"], "protocol_us")
    sizes = data["rows"][0]["bytes"]["sizes"]
    report(
        data,
        methods=METHODS,
        seed=SEED,
        dynamic={m: partial(replay, method=m, sizes=sizes) for m in DISPATCH},
        extra_routes={"prefix_first": prefix(source)},
        unprofiled=("dispatch", "local"),
        title="D82 · file dispatch on pandas dateutil failures",
        comparisons=[("hint", METHODS[:-1])],
    )
    ratios = [r["hint"]["wall_ns"] / r["bytes_first"]["wall_ns"] for r in data["rows"]]
    print(f"\nPaired median hint / bytes_first full wall was {median(ratios):.3f}×.")


def archive():
    with gzip.open(HERE / "stream_failure.json.gz", "rt") as f:
        return json.load(f)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        render(archive())
    else:
        path = Path(sys.argv[1])
        if path.exists():
            render(json.loads(path.read_text()))
        else:
            with TemporaryDirectory(dir=ROOT / "build") as tmp:
                data = measure(Path(tmp), methods=METHODS, seed=SEED, extra=extra)
            with path.open("x") as f:
                json.dump(data, f, separators=(",", ":"))
