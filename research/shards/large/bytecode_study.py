"""D121–128. Two consecutive jobs with an isolated bytecode prefix."""

import json
import sys
from functools import partial
from importlib.metadata import version
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from . import chain, dependency, exposure, literal, literal_report, live, series, stream
from .anchor_order import RESERVED
from .frame import rebuild
from .learn import ROOT, encode
from .run import MIXED_PANEL, execute

PANELS = ("index", "numerical", "mixed")
HANDOFF_PANELS = ("index", "numerical", "graph")
MODES = ("off", "one", "all")
ARMS = [f"{policy}_{mode}" for policy in ("median", "live") for mode in MODES]


def design(project, handoff=False):
    if handoff:
        if project == "mixed":
            raise ValueError("No mixed handoff study")
        i = HANDOFF_PANELS.index(project)
        return 126 + i, 5111 + i, ["live_switch", "live_one", "live_all", "median_all"]
    i = PANELS.index(project)
    return (121, 122, 125)[i], 4111 + i, ARMS


def inputs(project):
    if project == "index":
        data = literal_report.archive(project, True)
        literal_report.verify(data, project, True)
        return data, dependency.PINS
    if project not in (*PANELS, *HANDOFF_PANELS, "pooled"):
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


def job(base, panel, ref, feedback, policy, cache, *, count_cache=True, notify=False):
    start = clock()
    path = base / ("median.json" if policy == "median" else "live.json")
    profile = (
        json.loads(path.read_bytes()) if policy != "live" or not feedback else None
    )
    load = clock() - start if profile is not None else 0
    if policy == "median":
        t = series.inline_trial(
            base,
            profile,
            ref,
            "median",
            panel,
            feedback=feedback,
            notify=notify,
            bytecode=cache,
            stable_examples=panel == MIXED_PANEL,
        )
    elif feedback and policy in exposure.METHODS:
        t = stream.trial(
            base,
            ref,
            "stream_bytes",
            panel,
            feedback=True,
            bytecode=cache,
            priority="dateutil",
            dispatch=partial(exposure.dispatch, profile, policy),
        )
    elif feedback:
        t = literal.trial(
            base, panel, ref, "fixture", None, bytecode=cache, notify=notify
        )
    else:
        t = stream.trial(
            base,
            ref,
            "stream_bytes",
            panel,
            reserved=RESERVED if policy in ("anchor", "front") else None,
            dispatch=partial(
                live.dispatch, profile, "robust" if policy == "live" else policy
            ),
            bytecode=cache,
            stable_examples=panel == MIXED_PANEL,
        )
    return {
        "job": t,
        "load_ns": load,
        "cache": footprint(cache[1]) if count_cache else None,
    }


def measure(base, project, checkpoint, through, *, handoff=False):
    _, seed, arms = design(project, handoff)
    panel = live.STUDIES[project][0]
    data, target = inputs(project)
    if any(version(p) != v for p, v in target.items()):
        raise ValueError("Target drift")
    ref = chain.reference(data)
    feedback = project == "index"
    start = clock()
    oracle = execute(
        base,
        panel,
        reference=ref,
        feedback_start=start if feedback else None,
        stable_examples=panel == MIXED_PANEL,
    )
    elapsed = clock() - start
    vectors = profiles(data, project)
    start = clock()
    (base / "median.json").write_bytes(encode(vectors))
    write = clock() - start
    rng = Random(seed)
    result = {
        "packages": target,
        "oracle": oracle,
        "oracle_ns": elapsed,
        "write_ns": write,
        "rows": [],
    }
    if checkpoint.exists():
        result = json.loads(checkpoint.read_bytes())
        if result["packages"] != target or result["oracle"].get(
            "properties"
        ) != oracle.get("properties"):
            raise ValueError("Checkpoint drift")
    rows = result["rows"]
    if not len(rows) < through <= 7:
        raise ValueError("Invalid block limit")
    for i in range(through):
        if not feedback:
            (base / "live.json").write_bytes(encode(chain.profile(data, panel, i)))
        order = arms.copy()
        rng.shuffle(order)
        if i < len(rows):
            if list(rows[i]) != order:
                raise ValueError("Checkpoint order drift")
            continue
        row = {}
        for arm in order:
            policy, mode = arm.split("_")
            with TemporaryDirectory(dir=base) as temp:
                cache = (mode, Path(temp))
                row[arm] = [
                    job(base, panel, ref, feedback, policy, cache) for _ in range(2)
                ]
        rows.append(row)
        temp_path = checkpoint.with_suffix(".tmp")
        temp_path.write_bytes(encode(result))
        temp_path.replace(checkpoint)
        print(i, flush=True)


if __name__ == "__main__":
    project = sys.argv[1]
    path = Path(sys.argv[2])
    if path.exists():
        raise FileExistsError(path)
    checkpoint = path.with_name(path.name + ".partial")
    handoff = sys.argv[3:] == ["--handoff"]
    through = int(sys.argv[3]) if len(sys.argv) > 3 and not handoff else 7
    with TemporaryDirectory(dir=ROOT / "build") as temp:
        measure(Path(temp), project, checkpoint, through, handoff=handoff)
    if through == 7:
        checkpoint.rename(path)
