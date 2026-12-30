"""D46. Rebuild joint schedules, verify ownership, and compare with hybrid."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from .anchor import anchor, placement
from .anchor_report import worker_spreads
from .joint import METHODS, PANEL, ROUTERS, SOURCE, TARGET
from .replica_report import HERE, audit, read, render_table


def archive():
    with gzip.open(HERE / "joint.json.gz", "rt") as f:
        return json.load(f)


def render(
    data,
    *,
    panel=PANEL,
    old=SOURCE,
    new=TARGET,
    seed=2071,
    methods=METHODS,
    title="D46 · NumPy 2.3.1 → 2.3.2 joint assignment",
):
    audit(
        data,
        panel,
        old,
        new,
        seed,
        methods=methods,
        routers={"robust": placement, "anchor": anchor},
        split_profiles={"anchor": lambda s: s},
        joint_routers=ROUTERS,
    )
    render_table(
        data,
        title,
        methods=methods,
        first_only=("joint_one",),
    )
    calibration = data["source"]["jobs"][0]["wall_ns"]
    print(
        f"\nJoint_one charges {calibration / 1e6:.2f} ms of calibration from scratch."
    )
    rows = data["target"]["rows"]
    print("\nIndividual hybrid / candidate warm ratios with candidate wins.\n")
    for m in ROUTERS:
        ratios = [row["median"]["wall_ns"] / row[m]["wall_ns"] for row in rows]
        print(
            f"* {m} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/{len(rows)} wins."
        )
    worker_spreads(rows, methods)
    print("\nItem counts in worker order and files assigned to multiple workers.\n")
    for m in ("anchor", *ROUTERS):
        job = rows[0][m]
        counts = ", ".join(str(len(s)) for s in job["shards"])
        replicas = ", ".join(f for f, v in job["routes"].items() if len(v) > 1)
        print(f"* {m} — {counts} items. Shared files — {replicas or 'none'}.")


if __name__ == "__main__":
    render(read(Path(sys.argv[1])) if len(sys.argv) > 1 else archive())
