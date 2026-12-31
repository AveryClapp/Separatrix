"""D178. Test whether a lexical parallelism hint improves setup locality."""

import gzip
import json
import sys
import sysconfig
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from . import pool, queue_sklearn_report
from .forward_report import HERE, audit_job, check
from .frame import rebuild
from .frame_report import audit_history, bytes_plan, local_plan, planner
from .learn import encode
from .learn_report import blocks
from .live import compare
from .queue_sklearn import PANEL, SOURCE, TARGET
from .run import ROOT, execute
from .transfer_cache import require

ARMS = ["median", "bytes", "robust", "pool", "signal"]


def placement(profile, counts):
    if set(counts) != set(PANEL[1]) or any(
        type(x) is not int or x < 0 for x in counts.values()
    ):
        raise ValueError("Invalid signal counts")
    group = tuple(f for f in PANEL[1] if counts[f])
    if len(counts) - len(group) < 2:
        group = ()
    return pool.placement(profile, affinity=group)


def inputs():
    data = queue_sklearn_report.archive()
    profile = audit_history(data, PANEL, SOURCE, TARGET)
    ref = {k: data["target"][k] for k in ("ids", "outcomes")}
    return profile, ref, sum(j["wall_ns"] for j in data["source"]["jobs"])


def trial(base, profile, ref, arm):
    if arm != "signal":
        return pool.job(base, profile, ref, arm, PANEL)
    counts = {}

    def router(source):
        root = Path(sysconfig.get_path("platlib")) / PANEL[0]
        counts.update({f: (root / f).read_bytes().count(b"n_jobs") for f in PANEL[1]})
        return placement(source, counts)

    job = pool.routed_trial(base, profile, ref, "static", panel=PANEL, router=router)
    job["counts"] = counts
    return job


def measure(base):
    require(TARGET)
    _, ref, _ = inputs()
    start = clock()
    oracle = execute(base, PANEL, reference=ref)
    elapsed = clock() - start
    raw = queue_sklearn_report.archive()["source"]
    path = base / "history.json"
    start = clock()
    path.write_bytes(encode(rebuild(raw)))
    write = clock() - start
    rows = []
    rng = Random(10178)
    for i in range(7):
        order = ARMS.copy()
        rng.shuffle(order)
        row = {}
        for arm in order:
            print(i, arm, flush=True)
            history = None
            load = 0
            if arm != "bytes":
                start = clock()
                history = json.loads(path.read_bytes())
                load = clock() - start
            row[arm] = {"load_ns": load, "job": trial(base, history, ref, arm)}
        rows.append(row)
    return {
        "packages": TARGET,
        "oracle": oracle,
        "oracle_ns": elapsed,
        "write_ns": write,
        "rows": rows,
    }


def archive():
    with gzip.open(HERE / "pool_signal.json.gz", "rt") as f:
        return json.load(f)


def verify(result):
    profile, ref, calibration = inputs()
    ids = ref["ids"]
    check(result["oracle"], len(ids))
    if (
        result["packages"] != TARGET
        or result["oracle_ns"] < result["oracle"]["process_ns"]
        or result["write_ns"] <= 0
    ):
        raise ValueError("Reference drift")
    hybrid = planner(profile, ids, "median")
    rows = result["rows"]
    if not rows:
        raise ValueError("Missing blocks")
    counts = rows[0]["signal"]["job"]["counts"]
    sizes = rows[0]["bytes"]["job"]["sizes"]
    routes = {m: r(profile) for m, r in pool.ROUTERS.items() if m in ARMS}
    routes["signal"] = placement(profile, counts)
    for row in blocks(rows, 10178, ARMS):
        for arm, item in row.items():
            job = item["job"]
            if item["load_ns"] < 0 or (arm == "bytes") != (item["load_ns"] == 0):
                raise ValueError("Profile read drift")
            if arm == "median":
                expected = hybrid
            elif arm == "bytes":
                if job["sizes"] != sizes:
                    raise ValueError("File size drift")
                expected = bytes_plan(job, ids, PANEL)
            else:
                if job["routes"] != routes[arm] or (
                    arm == "signal" and job["counts"] != counts
                ):
                    raise ValueError("Route drift")
                expected = local_plan(profile, ids, "static", routes[arm])
            if arm != "median" and not 0 < job["route_ns"] < job["publish_ns"]:
                raise ValueError("Plan drift")
            audit_job(job, ids, expected, inline=True)
    return profile, ref, calibration + result["write_ns"], counts


def render(result):
    profile, ref, prior, counts = verify(result)
    known = set(profile["ids"])
    fresh = {i for i, n in enumerate(ref["ids"]) if n not in known}
    rows = result["rows"]
    print("# D178 · scikit-learn setup signal")
    print(
        f"\nAll 35 jobs matched {len(ref['ids']):,} verdicts, including {len(fresh)} IDs unseen in the prior release. Calibration and serialization cost {prior / 1e6:.2f} ms."
    )
    print("""
Positive files and zero-based worker assignments.

| File | Mentions | Ungrouped | Manual | Signal |
|:--|--:|--:|--:|--:|""")
    for f in PANEL[1]:
        if counts[f]:
            owners = [str(rows[0][arm]["job"]["routes"][f][0]) for arm in ARMS[2:]]
            print(f"| {f} | {counts[f]} | " + " | ".join(owners) + " |")
    print("""
Medians in ms. Prepare includes routing. Plan, phase and process
sum the workers. New is summed phase time on unmatched IDs. Gap
is the longest minus shortest worker. Warm includes the read.

| Arm | Read | Route | Prepare | Plan | Phase | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|""")
    times = {}
    for arm in ARMS:
        samples = []
        for row in rows:
            item = row[arm]
            t = item["job"]
            runs = t["runs"]
            proc = [r["process_ns"] for r in runs]
            wall = item["load_ns"] + t["wall_ns"]
            new = sum(
                u
                for shard, r in zip(t["shards"], runs)
                for i, u in zip(shard, r["us"])
                if i in fresh
            )
            samples.append(
                [
                    item["load_ns"],
                    t.get("route_ns", 0),
                    t["publish_ns"],
                    sum(r["plan_ns"] for r in runs),
                    sum(sum(r["us"]) for r in runs) * 1000,
                    new * 1000,
                    sum(proc),
                    max(proc) - min(proc),
                    wall,
                    wall + (0 if arm == "bytes" else prior),
                ]
            )
        cols = list(zip(*samples))
        times[arm] = cols[-2]
        print(f"| {arm} | " + " | ".join(f"{median(c) / 1e6:.2f}" for c in cols) + " |")
    passed = True
    for control in ARMS[:-1]:
        wins, gain, low, high = compare(times[control], times["signal"])
        passed &= wins >= 4 and gain >= 0.05
        print(
            f"\nSignal versus {control} paired warm savings {gain:.2%}, range {low:.2%} to {high:.2%}, {wins}/7 wins."
        )
    print(f"\nCriterion {'met' if passed else 'missed'}.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with (
            TemporaryDirectory(dir=ROOT / "build") as tmp,
            Path(sys.argv[1]).open("xb") as f,
        ):
            result = measure(Path(tmp))
            f.write(encode(result))
    else:
        result = archive()
    render(result)
