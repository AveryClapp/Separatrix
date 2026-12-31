"""Check private groups, dynamic ownership, historical profiles and timing."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from . import pool, pool_signal, stream
from .forward_report import HERE, audit_job, check
from .frame_report import bytes_plan, local_plan, planner
from .learn_report import blocks
from .live import compare
from .pool_queue import ARMS, LIVE, PANEL, RELEASES, depth, inputs, order


def archive(release):
    with gzip.open(HERE / f"pool_queue_{release}.json.gz", "rt") as f:
        return json.load(f)


def verify(data, release):
    raw, profile, ref, pins = inputs(release)
    ids = ref["ids"]
    check(data["oracle"], len(ids))
    if (
        data["packages"] != pins
        or data["oracle_ns"] < data["oracle"]["process_ns"]
        or any(data["writes"][str(k)] <= 0 for k in (1, 3))
    ):
        raise ValueError("Reference drift")
    rows = data["rows"]
    if not rows:
        raise ValueError("Missing jobs")
    sizes = rows[0]["bytes"]["job"]["sizes"]
    features = {f: [v] for f, v in sizes.items()}
    counts = rows[0]["signal"]["job"]["counts"]
    routes = {
        "pool": pool.ROUTERS["pool"](profile),
        "signal": pool_signal.placement(profile, counts),
    }
    one = {**profile, "samples": profile["samples"][:1]}
    plans = {
        arm: order(
            one if arm == "one" else None if arm == "cold" else profile,
            features,
            counts,
            arm,
        )
        for arm in LIVE
    }
    hybrid = planner(profile, ids, "median")
    for row in blocks(rows, 10179 + RELEASES.index(release), ARMS):
        for arm, item in row.items():
            job = item["job"]
            load = item["load_ns"]
            if type(load) is not int or load < 0 or bool(load) != bool(depth(arm)):
                raise ValueError("Profile load drift")
            if arm != "median" and not 0 < job["route_ns"] < job["publish_ns"]:
                raise ValueError("Route timing drift")
            if (arm in LIVE or arm == "signal") and job["counts"] != counts:
                raise ValueError("Signal drift")
            if arm in LIVE:
                if job["features"] != features:
                    raise ValueError("Feature drift")
                files, n = plans[arm]
                expected = stream.replay(
                    ids, files, False, job["trace"], job["runs"], bundle=n
                )
            elif arm == "median":
                expected = hybrid
            elif arm == "bytes":
                if job["sizes"] != sizes:
                    raise ValueError("Byte drift")
                expected = bytes_plan(job, ids, PANEL)
            else:
                if job["routes"] != routes[arm]:
                    raise ValueError("Route drift")
                expected = local_plan(profile, ids, "static", routes[arm])
            audit_job(job, ids, expected, inline=True)
    prior = {0: 0}
    for k in (1, 3):
        prior[k] = sum(j["wall_ns"] for j in raw["jobs"][:k]) + data["writes"][str(k)]
    return profile, ref, prior, plans, counts


def timing_table(data, arms, prior, marked, fresh):
    print("""
Medians in ms. Prepare includes routing and signal extraction
when applicable. Plan, phase and process sum all workers. Signal
and new are overlapping subsets of phase time. Gap is longest
minus shortest worker duration. Warm includes the read.

| Arm | Read | Prepare | Plan | Phase | Signal | New | Process | Gap | Warm | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|""")
    times = {}
    for arm in arms:
        samples = []
        for row in data["rows"]:
            item = row[arm]
            t = item["job"]
            runs = t["runs"]
            wall = item["load_ns"] + t["wall_ns"]
            durations = [r["process_ns"] for r in runs]
            phases = {
                i: us * 1000
                for shard, r in zip(t["shards"], runs)
                for i, us in zip(shard, r["us"])
            }
            samples.append(
                [
                    item["load_ns"],
                    t["publish_ns"],
                    sum(r["plan_ns"] for r in runs),
                    sum(phases.values()),
                    sum(phases[i] for i in marked),
                    sum(phases[i] for i in fresh),
                    sum(durations),
                    max(durations) - min(durations),
                    wall,
                    wall + prior[arm],
                ]
            )
        cols = list(zip(*samples))
        times[arm] = cols[-2:]
        print(
            "| "
            + arm
            + " | "
            + " | ".join(f"{median(c) / 1e6:.2f}" for c in cols)
            + " |"
        )
    print("""
Paired median savings and wins out of seven.

| Candidate | Control | Warm | Warm range | Scratch |
|:--|:--|--:|--:|--:|""")
    return times


def render(data, release):
    profile, ref, prior, plans, counts = verify(data, release)
    known = set(profile["ids"])
    ids = ref["ids"]
    fresh = {i for i, v in enumerate(ids) if v not in known}
    marked = {i for i, v in enumerate(ids) if counts[v.split("::", 1)[0]]}
    print(f"# D{179 + RELEASES.index(release)} · scikit-learn {release}")
    print(
        f"\nAll 56 jobs matched {len(ids):,} verdicts, {len(fresh)} IDs new. Calibration with extraction and writing took {prior[1] / 1e6:.2f} ms for one job and {prior[3] / 1e6:.2f} ms for three."
    )
    print(f"\nSignal files covering {len(marked):,} cases in manifest order.\n")
    for f in PANEL[1]:
        if counts[f]:
            print(f"* {f} ({counts[f]} mentions)")
    files, n = plans["queue"]
    print(
        "\nPositions differing from queue before live claims, including private files.\n"
    )
    for arm in LIVE[:-1]:
        seq, k = plans[arm]
        print(
            f"* {arm} differs at {sum(x != y for x, y in zip(files, seq))} positions. Worker zero starts with {k} {'file' if k == 1 else 'files'} versus {n}."
        )
    times = timing_table(
        data, ARMS, {arm: prior[depth(arm)] for arm in ARMS}, marked, fresh
    )
    passed = True
    for candidate, control in [("queue", arm) for arm in ARMS[:-1]] + [
        ("cold", "bytes")
    ]:
        wins, gain, low, high = compare(times[control][0], times[candidate][0])
        sw, sg, *_ = compare(times[control][1], times[candidate][1])
        print(
            f"| {candidate} | {control} | {gain:.2%} ({wins}) | {low:.2%} to {high:.2%} | {sg:.2%} ({sw}) |"
        )
        success = wins >= 4 and gain >= (
            0.05 if control in ("median", "bytes") else 0.02
        )
        if candidate == "queue":
            passed &= success
        else:
            cold = success
    print(
        f"\nQueue criterion {'met' if passed else 'missed'}. Cold criterion {'met' if cold else 'missed'}."
    )


if __name__ == "__main__":
    name = sys.argv[1]
    render(
        archive(name)
        if len(sys.argv) == 2
        else json.loads(Path(sys.argv[2]).read_bytes()),
        name,
    )
