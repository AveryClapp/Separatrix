"""Rebuild mixed private and shared plans in full collection coordinates."""

import gzip
import json
import sys
from functools import partial
from pathlib import Path
from statistics import median

from .anchor_report import worker_spreads
from .joint import ROUTERS
from .queue_report import reconstruct as full_queue
from .replica_report import HERE, audit, read, render_table
from .reserve import (
    METHODS,
    NP_NEW,
    NP_OLD,
    NUMPY,
    SCI,
    SCI_NEW,
    SCI_OLD,
    reconstruct,
    reserve,
    shared_file,
)


def archive(project):
    with gzip.open(HERE / f"reserve_{project}.json.gz", "rt") as f:
        return json.load(f)


def render(data, project):
    panel, old, new, seed, title = {
        "scipy": (SCI, SCI_OLD, SCI_NEW, 2077, "D52 · SciPy partial queue"),
        "numpy": (NUMPY, NP_OLD, NP_NEW, 2078, "D53 · NumPy partial queue"),
    }[project]
    variants = ("reserve_one", "reserve")
    dynamic = {m: partial(reconstruct, method=m) for m in variants}
    dynamic["novelty"] = partial(full_queue, method="novelty")
    audit(
        data,
        panel,
        old,
        new,
        seed,
        methods=METHODS,
        routers={"fixed": reserve},
        joint_routers={"joint_one": ROUTERS["joint_one"]},
        dynamic=dynamic,
    )
    render_table(
        data, title, methods=METHODS, first_only=("joint_one", "novelty", "reserve_one")
    )
    calibration = data["source"]["jobs"][0]["wall_ns"]
    print(
        f"\nJoint_one, novelty and reserve_one each charge {calibration / 1e6:.2f} ms of calibration from scratch."
    )
    rows = data["target"]["rows"]
    print("\nPaired warm ratios, ranges and candidate wins.\n")
    for m in variants:
        for control in ("median", "novelty"):
            ratios = [row[control]["wall_ns"] / row[m]["wall_ns"] for row in rows]
            print(
                f"* {control} / {m} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/{len(rows)} wins."
            )
    worker_spreads(rows, METHODS)
    print(
        "\nMedian summed claim time is included in wall. The last two columns give median within-job ranges of worker phase sums before and after including the shared file.\n"
    )
    print(
        "| Policy | Shared file | Batches | Claims (ms) | Private spread (ms) | Final spread (ms) |"
    )
    print("|:--|:--|--:|--:|--:|--:|")
    ids = data["target"]["ids"]
    for m in ("fixed", *variants):
        shared = shared_file(rows[0][m]["routes"])
        samples = []
        for row in rows:
            job = row[m]
            private = []
            totals = []
            for shard, r in zip(job["shards"], job["runs"]):
                private.append(
                    sum(
                        t
                        for i, t in zip(shard, r["us"])
                        if ids[i].split("::", 1)[0] != shared
                    )
                )
                totals.append(sum(r["us"]))
            samples.append(
                (
                    sum(r.get("dispatch_ns", 0) for r in job["runs"]) / 1e6,
                    (max(private) - min(private)) / 1000,
                    (max(totals) - min(totals)) / 1000,
                )
            )
        print(
            f"| {m} | {shared} | {len(rows[0][m].get('trace', []))} | "
            + " | ".join(f"{median(c):.2f}" for c in zip(*samples))
            + " |"
        )


if __name__ == "__main__":
    name = sys.argv[1]
    if name not in ("scipy", "numpy"):
        raise ValueError("Expected scipy or numpy")
    render(read(Path(sys.argv[2])) if len(sys.argv) > 2 else archive(name), name)
