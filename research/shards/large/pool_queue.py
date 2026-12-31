"""D179–180. Give one worker a setup-sharing prefix, then claim files."""

import json
import sys
import sysconfig
from fractions import Fraction
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from . import (
    pool,
    pool_report,
    pool_signal,
    queue_sklearn,
    queue_sklearn_report,
    stream,
)
from .frame import rebuild
from .frame_report import audit_history
from .groupby import files
from .learn import encode
from .pool import PANEL
from .run import ROOT, execute
from .transfer_cache import require

RELEASES = ("1.9.0", "1.8.0")
LIVE = ("ungrouped", "cold", "one", "queue")
ARMS = ["median", "bytes", "pool", "signal", *LIVE]


def inputs(release):
    if release == "1.9.0":
        raw, spec = queue_sklearn_report.archive(), queue_sklearn
    elif release == "1.8.0":
        raw, spec = pool_report.archive(), pool
    else:
        raise ValueError("Unknown target")
    profile = audit_history(raw, PANEL, spec.SOURCE, spec.TARGET)
    ref = {k: raw["target"][k] for k in ("ids", "outcomes")}
    return raw["source"], profile, ref, spec.TARGET


def depth(arm):
    return 0 if arm in ("cold", "bytes") else 1 if arm == "one" else 3


def order(profile, features, counts, arm):
    names = PANEL[1]
    if (
        arm not in LIVE
        or set(counts) != set(names)
        or set(features) != set(names)
        or any(type(x) is not int or x < 0 for x in counts.values())
    ):
        raise ValueError("File signal drift")
    if arm == "cold":
        ranked = stream.order(PANEL, features, "stream_bytes")
    else:
        costs = files(profile, dispatch=0)
        if set(costs) != set(names) or len(profile["samples"]) != depth(arm):
            raise ValueError("History drift")
        vectors = {f: [x + c for x in times] for f, (times, c) in costs.items()}
        totals = list(map(sum, zip(*vectors.values())))
        ranked = sorted(
            names,
            key=lambda f: -max(Fraction(x, t) for x, t in zip(vectors[f], totals)),
        )
    group = [f for f in names if counts[f]]
    if arm == "ungrouped" or not group or len(group) > len(names) - 2:
        return ranked, 1
    return group + [f for f in ranked if f not in group], len(group)


def trial(base, profile, ref, arm):
    if arm not in LIVE:
        return pool_signal.trial(base, profile, ref, arm)
    counts = {}

    def dispatch(features):
        root = Path(sysconfig.get_path("platlib")) / PANEL[0]
        counts.update({f: (root / f).read_bytes().count(b"n_jobs") for f in PANEL[1]})
        return order(profile, features, counts, arm)

    job = stream.trial(base, ref, "stream_bytes", PANEL, bundle_dispatch=dispatch)
    job["counts"] = counts
    return job


def measure(base, release):
    raw, _, ref, pins = inputs(release)
    require(pins)
    start = clock()
    oracle = execute(base, PANEL, reference=ref)
    elapsed = clock() - start
    writes = {}
    for n in (1, 3):
        start = clock()
        if n == 3:
            profile = rebuild(raw)
        else:
            job = raw["jobs"][0]
            times = [None] * len(raw["ids"])
            for shard, run in zip(job["shards"], job["runs"]):
                for i, t in zip(shard, run["protocol_us"]):
                    times[i] = t
            profile = {"ids": raw["ids"], "samples": [{"us": times}]}
        (base / f"source{n}.json").write_bytes(encode(profile))
        writes[str(n)] = clock() - start
    rng = Random(10179 + RELEASES.index(release))
    rows = []
    for i in range(7):
        arms = ARMS.copy()
        rng.shuffle(arms)
        row = {}
        for arm in arms:
            print(i, arm, flush=True)
            load = 0
            history = None
            n = depth(arm)
            if n:
                start = clock()
                history = json.loads((base / f"source{n}.json").read_bytes())
                load = clock() - start
            row[arm] = {"load_ns": load, "job": trial(base, history, ref, arm)}
        rows.append(row)
    return {
        "packages": pins,
        "oracle": oracle,
        "oracle_ns": elapsed,
        "writes": writes,
        "rows": rows,
    }


if __name__ == "__main__":
    with (
        TemporaryDirectory(dir=ROOT / "build") as tmp,
        Path(sys.argv[2]).open("xb") as f,
    ):
        f.write(encode(measure(Path(tmp), sys.argv[1])))
