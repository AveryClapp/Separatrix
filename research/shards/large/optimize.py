"""D193. Independent optimization suite for prospective peak-share validation."""

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from . import frame, frontier, steal
from .forward_report import audit_job, check, verify_panel
from .frame_report import bytes_plan
from .learn import encode
from .residual import SCI, SCI_NEW
from .run import OPTIMIZE_PANEL as PANEL
from .run import ROOT, execute
from .transfer_cache import require


def validate(source, target):
    for data, pins in ((source, SCI), (target, SCI_NEW)):
        verify_panel(data, PANEL, pins)
        check(data["oracle"], len(data["ids"]))
        if data["oracle_ns"] < data["oracle"]["process_ns"]:
            raise ValueError("Missing serial cost")
    frame.rebuild(source)
    if len(source["jobs"]) != 3:
        raise ValueError("Missing source history")
    ids = source["ids"]
    for job in source["jobs"]:
        if job["sizes"] != source["jobs"][0]["sizes"]:
            raise ValueError("Source size drift")
        audit_job(job, ids, bytes_plan(job, ids, PANEL), inline=True)
    return PANEL, source, {k: target[k] for k in ("ids", "outcomes")}, SCI_NEW


def measure(base, source):
    if source is None:
        require(SCI)
        raw = frame.measure(base, None, panel=PANEL)
        raw["packages"] = SCI
        verify_panel(raw, PANEL, SCI)
        return raw
    require(SCI_NEW)
    start = clock()
    oracle = execute(base, PANEL)
    elapsed = clock() - start
    target = {
        "packages": SCI_NEW,
        "ids": oracle.pop("ids"),
        "outcomes": oracle.pop("outcomes"),
        "oracle": oracle,
        "oracle_ns": elapsed,
    }
    data = steal.experiment(
        validate(source, target),
        base,
        10193,
        frontier.ARMS,
        frontier.CALIBRATED,
        frontier.trial,
    )
    return {"source": source, "target": target, **data}


if __name__ == "__main__":
    with (
        TemporaryDirectory(dir=ROOT / "build") as tmp,
        Path(sys.argv[1]).open("xb") as f,
    ):
        prior = (
            json.loads(Path(sys.argv[2]).read_bytes()) if len(sys.argv) > 2 else None
        )
        f.write(encode(measure(Path(tmp), prior)))
