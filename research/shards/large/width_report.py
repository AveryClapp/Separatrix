"""D167. Rebuild both width models and audit subset timings."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from . import elastic_report
from .combined_report import replay_stream
from .forward_report import HERE, audit_job, check
from .learn_report import blocks, bytes_plan
from .width_trial import ARMS, PANEL, dispatch, frame, learn, live, reference, stream


def archive():
    with gzip.open(HERE / "width_trial.json.gz", "rt") as f:
        return json.load(f)


def verify(data):
    source, target = data["source"], data["target"]
    for side, pins in [("source", learn.SCI), ("target", learn.SCI_NEW)]:
        ref = reference(side)
        item = data[side]
        if (
            item["packages"] != pins
            or item["oracle_ns"] < item["oracle"]["process_ns"]
            or (side == "source" and any(item[k] != v for k, v in ref.items()))
        ):
            raise ValueError("Serial reference drift")
        check(item["oracle"], len(ref["ids"]))
    if len(source["rows"]) != 7 or source["write_ns"] <= 0:
        raise ValueError("Invalid scouts")
    ids = source["ids"]
    sizes = source["jobs"][0]["sizes"]
    features = {f: [v] for f, v in sizes.items()}
    for job in source["jobs"]:
        if job["sizes"] != sizes:
            raise ValueError("Source size drift")
        audit_job(job, ids, bytes_plan(job, ids, PANEL), inline=True)
    current = reference("target")["ids"]
    hybrid = live.planner(frame.rebuild(source), current, "median")
    choices = []
    for i, row in enumerate(blocks(target["rows"], 10167, ARMS)):
        scout = source["rows"][i]
        job = scout["job"]
        if scout["record_ns"] < job["wall_ns"]:
            raise ValueError("Scout timing drift")
        audit_job(
            job, ids, replay_stream(ids, PANEL, "scout", features, job), inline=True
        )
        profile = learn.summary(ids, PANEL, job)
        widths = {}
        for arm, item in row.items():
            t = item["job"]
            if item["load_ns"] <= 0:
                raise ValueError("Missing profile read")
            if arm == "median":
                expected = hybrid
            else:
                if (
                    t["features"] != target["rows"][0]["fixed"]["job"]["features"]
                    or not 0 < t["route_ns"] < t["publish_ns"]
                ):
                    raise ValueError("Target feature drift")
                files, k = dispatch(profile, arm)
                widths[arm] = (3 if k else 1) if arm == "single" else k
                expected = stream.replay(current, files, k, t["trace"], t["runs"])
            audit_job(t, current, expected, inline=True)
        choices.append(widths)
    return choices


def leader_shares(source):
    previous = elastic_report.archive("numerical")
    ids = elastic_report.verify(previous, "numerical", instrument="elastic")["source"][
        "ids"
    ]
    print("""
Exploratory fixed-setup leader share of total modeled work.
Projected removes one file from each D165 scout. Fresh measures
the smaller panel directly. The first file in the queue was
the same throughout.

| Scout | Leader | Min | Median | Max |
|:--|:--|--:|--:|--:|""")
    leaders = set()
    for name, cases, panel, jobs in [
        (
            "Projected",
            ids,
            learn.STUDIES["numerical"][0],
            [r["observed"]["job"] for r in previous["rows"]],
        ),
        ("Fresh", source["ids"], PANEL, [r["job"] for r in source["rows"]]),
    ]:
        shares = []
        for job in jobs:
            profile = learn.summary(cases, panel, job)
            costs = {
                f: sum(v[2:4]) + 50 * v[0] for f, v in profile.items() if f in PANEL[1]
            }
            leader = max(costs, key=costs.get)
            leaders.add(leader)
            shares.append(costs[leader] / sum(costs.values()))
        if len(leaders) != 1:
            raise ValueError("Leader changed")
        print(
            f"| {name} | {leader} | {min(shares):.2%} | {median(shares):.2%} | {max(shares):.2%} |"
        )


def render(data):
    choices = verify(data)
    src, dst = data["source"], data["target"]
    calibration = src["write_ns"] + sum(t["wall_ns"] for t in src["jobs"])
    prior = [r["record_ns"] for r in src["rows"]]
    print("# D167 · selected SciPy subset")
    print(
        f"\nSeven scouts matched {len(src['ids']):,} source verdicts and 28 targets matched {len(dst['oracle']['us']):,} verdicts. Median scout including write {median(prior) / 1e6:.2f} ms. Hybrid calibration including extraction and write {calibration / 1e6:.2f} ms."
    )
    changed = sum(r["elastic"] != r["fixed"] for r in choices)
    print(
        f"\nSetup scenarios changed {changed}/7 choices. Widths in block order follow."
    )
    for arm in ARMS[1:]:
        print(f"\n* {arm} " + ", ".join(str(r[arm]) for r in choices))
    print("""
Medians in ms. Plan, phase and process sum workers. Warm includes
read and publication. Pair adds the required source job. Scratch
also charges calibration to hybrid.

| Arm | Read | Publish | Plan | Phase | Process | Warm | Pair | Scratch |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|""")
    times = {}
    for arm in ARMS:
        samples = []
        for row, p in zip(dst["rows"], prior):
            item = row[arm]
            job = item["job"]
            wall = job["wall_ns"] + item["load_ns"]
            runs = job["runs"]
            samples.append(
                [
                    item["load_ns"],
                    job["publish_ns"],
                    sum(r["plan_ns"] for r in runs),
                    sum(sum(r["us"]) for r in runs) * 1000,
                    sum(r["process_ns"] for r in runs),
                    wall,
                    wall + p,
                    wall + p + (calibration if arm == "median" else 0),
                ]
            )
        columns = list(zip(*samples))
        times[arm] = columns[5]
        print(
            "| "
            + arm
            + " | "
            + " | ".join(f"{median(c) / 1e6:.2f}" for c in columns)
            + " |"
        )
    passed = changed >= 5
    for arm in ARMS[:-1]:
        wins, gain, low, high = live.compare(times[arm], times["elastic"])
        print(
            f"\nElastic versus {arm} paired warm savings {gain:.2%}, range {low:.2%} to {high:.2%}, {wins}/7 wins."
        )
        passed &= wins >= 4 and gain >= (0.05 if arm == "median" else 0.02)
    leader_shares(src)
    print(f"\nCriterion {'met' if passed else 'missed'}.")


if __name__ == "__main__":
    render(
        archive()
        if len(sys.argv) == 1
        else {
            s: json.loads((Path(sys.argv[1]) / f"{s}.json").read_bytes())
            for s in ("source", "target")
        }
    )
