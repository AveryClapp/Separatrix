"""D167. Compare setup scenarios on a preselected SciPy subset."""

import json
import sys
from functools import partial
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from . import frame, learn, live, series, stream
from .bytecode_study import inputs
from .run import ROOT, execute
from .run import WIDTH_PANEL as PANEL
from .transfer_cache import require

ARMS = ["median", "single", "fixed", "elastic"]


def reference(side):
    data = inputs("numerical")[0][side]
    selected = [
        (n, o)
        for n, o in zip(data["ids"], data["outcomes"])
        if n.split("::", 1)[0] in PANEL[1]
    ]
    ids, outcomes = zip(*selected)
    return {"ids": list(ids), "outcomes": list(outcomes)}


def dispatch(profile, method):
    if method == "fixed":
        profile = {f: [n, 50 * n, *rest] for f, (n, _, *rest) in profile.items()}
        method = "elastic"
    return live.dispatch(profile, method)


def measure(base, folder, side):
    source = side == "source"
    pins = learn.SCI if source else learn.SCI_NEW
    require(pins)
    ref = reference(side)
    rng = Random(10167)
    if source:
        data = frame.measure(base, None, panel=PANEL)
        if any(data[k] != v for k, v in ref.items()):
            raise ValueError("Source drift")
        start = clock()
        (folder / "median.json").write_bytes(learn.encode(frame.rebuild(data)))
        data["write_ns"] = clock() - start
    else:
        start = clock()
        oracle = execute(base, PANEL, reference=ref)
        data = {"oracle_ns": clock() - start, "oracle": oracle}
    rows = []
    for i in range(7):
        print(side, i, flush=True)
        path = folder / f"profile{i}.json"
        if source:
            start = clock()
            job = stream.trial(base, ref, "scout", PANEL, protocol=True)
            path.write_bytes(learn.encode(learn.summary(ref["ids"], PANEL, job)))
            rows.append({"job": job, "record_ns": clock() - start})
        else:
            row = {}
            order = ARMS.copy()
            rng.shuffle(order)
            for arm in order:
                start = clock()
                profile = json.loads(
                    ((folder / "median.json") if arm == "median" else path).read_bytes()
                )
                load = clock() - start
                if arm == "median":
                    job = series.inline_trial(base, profile, ref, "median", PANEL)
                else:
                    job = stream.trial(
                        base,
                        ref,
                        "stream_bytes",
                        PANEL,
                        dispatch=partial(dispatch, profile, arm),
                    )
                row[arm] = {"job": job, "load_ns": load}
            rows.append(row)
    return {**data, "rows": rows, "packages": pins}


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    side = sys.argv[2]
    if side == "source":
        folder.mkdir()
    elif side != "target":
        raise ValueError(side)
    with (
        TemporaryDirectory(dir=ROOT / "build") as tmp,
        (folder / f"{side}.json").open("xb") as f,
    ):
        f.write(learn.encode(measure(Path(tmp), folder, side)))
