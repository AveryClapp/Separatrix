"""D183–186. Preserve setup affinity until another worker needs the file."""

import json
import sys
import sysconfig
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock
from time import time_ns

from . import fanout, frame, pool_queue, series, stream
from .forward_report import audit_job, check, verify_panel
from .frame_report import bytes_plan
from .learn import encode
from .run import ROOT, UNION_PANEL, execute
from .transfer_cache import require

PANELS = ("fanout", "latest", "prior", "union")
ARMS = ["median", "bytes", "live", "fixed", "steal", "spread"]


def combined():
    _, a, x, pins = inputs("latest")
    _, b, y, other = inputs("fanout")
    if pins != other or any(a["packages"][k] != v for k, v in b["packages"].items()):
        raise ValueError("Incompatible environments")
    return (
        {k: a[k] + b[k] for k in ("ids", "outcomes")},
        {k: x[k] + y[k] for k in ("ids", "outcomes")},
        b["packages"],
        pins,
    )


def calibrate(base):
    expected, _, pins, _ = combined()
    require(pins)
    raw = frame.measure(base, None, panel=UNION_PANEL)
    raw["packages"] = pins
    if any(raw[k] != v for k, v in expected.items()):
        raise ValueError("Combined serial drift")
    return raw


def inputs(project, source=None):
    if project == "union":
        expected, ref, old, pins = combined()
        if not source or any(source[k] != v for k, v in expected.items()):
            raise ValueError("Combined reference drift")
        verify_panel(source, UNION_PANEL, old)
        ids = source["ids"]
        check(source["oracle"], len(ids))
        if source["oracle_ns"] < source["oracle"]["process_ns"]:
            raise ValueError("Missing reference cost")
        frame.rebuild(source)
        for job in source["jobs"]:
            if job["sizes"] != source["jobs"][0]["sizes"]:
                raise ValueError("Combined byte drift")
            audit_job(job, ids, bytes_plan(job, ids, UNION_PANEL), inline=True)
        return UNION_PANEL, source, ref, pins
    if source is not None:
        raise ValueError("Unexpected source")
    if project == "fanout":
        data = fanout.archive()
        fanout.verify(data)
        target = data["target"]
        ref = {k: target[k] for k in ("ids", "outcomes")}
        return fanout.PANEL, data["source"], ref, target["packages"]
    release = pool_queue.RELEASES[PANELS.index(project) - 1]
    raw, _, ref, pins = pool_queue.inputs(release)
    return pool_queue.PANEL, raw, ref, pins


def order(panel, features, counts, arm):
    names = panel[1]
    if (
        arm not in ("fixed", "steal", "spread")
        or set(counts) != set(names)
        or any(type(x) is not int or x < 0 for x in counts.values())
    ):
        raise ValueError("Invalid setup group")
    ranked = stream.order(panel, features, "stream_bytes")
    marked = [f for f in names if counts[f]]
    plain = [f for f in ranked if not counts[f]]
    if not marked or len(plain) < 2:
        return ranked, 1 if arm == "fixed" else 0
    if arm == "steal":
        return [marked[0], *plain, *reversed(marked[1:])], len(marked) - 1
    return marked + plain, len(marked) if arm == "fixed" else 0


def trial(base, panel, ref, arm, profile):
    if arm in ("median", "bytes"):
        return series.trial(base, profile, ref, arm, panel)
    if arm == "live":
        return stream.trial(base, ref, "stream_bytes", panel)
    counts = {}

    def dispatch(features):
        root = Path(sysconfig.get_path("platlib")) / panel[0]
        counts.update({f: (root / f).read_bytes().count(b"n_jobs") for f in panel[1]})
        return order(panel, features, counts, arm)

    kwargs = {"bundle_dispatch" if arm == "fixed" else "steal_dispatch": dispatch}
    job = stream.trial(base, ref, "stream_bytes", panel, **kwargs)
    job["counts"] = counts
    return job


def measure(base, project, source=None):
    result = experiment(
        inputs(project, source),
        base,
        10183 + PANELS.index(project),
        ARMS,
        {"median"},
        trial,
    )
    return {**({"source": source} if source is not None else {}), **result}


def experiment(
    dataset,
    base,
    seed,
    methods,
    calibrated,
    run_trial,
    *,
    feedback=False,
    extract=frame.rebuild,
):
    panel, raw, ref, pins = dataset
    require(pins)
    start = clock()
    oracle = execute(
        base, panel, reference=ref, feedback_start=start if feedback else None
    )
    elapsed = clock() - start
    path = base / "profile.json"
    start = clock()
    path.write_bytes(encode(extract(raw)))
    write = clock() - start
    rng = Random(seed)
    rows = []
    for i in range(7):
        arms = methods.copy()
        rng.shuffle(arms)
        row = {}
        for arm in arms:
            print(i, arm, flush=True)
            civil = time_ns()
            start = clock()
            profile = None
            load = 0
            if arm in calibrated:
                profile = json.loads(path.read_bytes())
                load = clock() - start
            job = run_trial(base, panel, ref, arm, profile)
            row[arm] = {
                "job": job,
                "load_ns": load,
                "elapsed_ns": clock() - start,
                "civil_ns": time_ns() - civil,
            }
        rows.append(row)
    return {
        "packages": pins,
        "oracle": oracle,
        "oracle_ns": elapsed,
        "write_ns": write,
        "rows": rows,
    }


if __name__ == "__main__":
    with (
        TemporaryDirectory(dir=ROOT / "build") as tmp,
        Path(sys.argv[2]).open("xb") as f,
    ):
        if sys.argv[1] == "calibrate":
            result = calibrate(Path(tmp))
        else:
            source = (
                json.loads(Path(sys.argv[3]).read_bytes())
                if sys.argv[1] == "union"
                else None
            )
            result = measure(Path(tmp), sys.argv[1], source)
        f.write(encode(result))
