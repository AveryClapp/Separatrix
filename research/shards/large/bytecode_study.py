"""D121–123. Two consecutive jobs with an isolated bytecode prefix."""

import json
import sys
from functools import partial
from importlib.metadata import version
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from . import chain, dependency, literal, literal_report, live, series, stream
from .frame import rebuild
from .learn import ROOT, encode
from .run import execute

PANELS = ("index", "numerical", "mixed")
MODES = ("off", "one", "all")
ARMS = [f"{policy}_{mode}" for policy in ("median", "live") for mode in MODES]


def inputs(project):
    if project == "index":
        data = literal_report.archive(project, True)
        literal_report.verify(data, project, True)
        return data, dependency.PINS
    if project not in PANELS:
        raise ValueError("Unknown project")
    return live.history(
        project, live.archive(project) if project == "mixed" else {}
    ), live.STUDIES[project][2]


def profiles(data, project):
    if project == "index":
        return series.history(data["source"], "protocol_us")
    return rebuild(data["source"])


def footprint(prefix):
    files = list(prefix.rglob("*.pyc"))
    return [len(files), sum(p.stat().st_size for p in files)]


def job(base, panel, ref, feedback, policy, cache):
    start = clock()
    path = base / (policy + ".json")
    profile = (
        json.loads(path.read_bytes()) if policy == "median" or not feedback else None
    )
    load = clock() - start if profile is not None else 0
    if policy == "median":
        t = series.inline_trial(
            base, profile, ref, "median", panel, feedback=feedback, bytecode=cache
        )
    elif feedback:
        t = literal.trial(base, panel, ref, "fixture", None, bytecode=cache)
    else:
        t = stream.trial(
            base,
            ref,
            "stream_bytes",
            panel,
            dispatch=partial(live.dispatch, profile, "robust"),
            bytecode=cache,
        )
    return {"job": t, "load_ns": load, "cache": footprint(cache[1])}


def measure(base, project):
    panel = live.STUDIES[project][0]
    data, target = inputs(project)
    if any(version(p) != v for p, v in target.items()):
        raise ValueError("Target drift")
    ref = chain.reference(data)
    feedback = project == "index"
    start = clock()
    oracle = execute(
        base, panel, reference=ref, feedback_start=start if feedback else None
    )
    elapsed = clock() - start
    vectors = profiles(data, project)
    start = clock()
    (base / "median.json").write_bytes(encode(vectors))
    write = clock() - start
    rng = Random(4111 + PANELS.index(project))
    rows = []
    for i in range(7):
        if not feedback:
            (base / "live.json").write_bytes(encode(chain.profile(data, panel, i)))
        order = ARMS.copy()
        rng.shuffle(order)
        row = {}
        for arm in order:
            policy, mode = arm.split("_")
            with TemporaryDirectory(dir=base) as temp:
                cache = (mode, Path(temp))
                row[arm] = [
                    job(base, panel, ref, feedback, policy, cache) for _ in range(2)
                ]
        rows.append(row)
        print(i, flush=True)
    return {
        "packages": target,
        "oracle": oracle,
        "oracle_ns": elapsed,
        "write_ns": write,
        "rows": rows,
    }


if __name__ == "__main__":
    project = sys.argv[1]
    path = Path(sys.argv[2])
    if path.exists():
        raise FileExistsError(path)
    with TemporaryDirectory(dir=ROOT / "build") as temp:
        result = measure(Path(temp), project)
    with path.open("xb") as f:
        f.write(encode(result))
