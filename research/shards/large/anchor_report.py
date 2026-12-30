"""D45. Audit dominant-file placement and measure straggler effects."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from .anchor import METHODS, PANEL, SOURCE, TARGET, anchor, first, placement
from .replica_report import HERE, audit, read, render_table


def archive():
    with gzip.open(HERE / "anchor.json.gz", "rt") as f:
        return json.load(f)


def render(data):
    audit(
        data,
        PANEL,
        SOURCE,
        TARGET,
        2070,
        methods=METHODS,
        routers={
            "robust": placement,
            "anchor": anchor,
            "anchor_one": lambda s: anchor(first(s)),
        },
        split_profiles={"anchor": lambda s: s, "anchor_one": first},
    )
    render_table(
        data,
        "D45 · dominant-file split on NumPy",
        methods=METHODS,
        first_only=("anchor_one",),
    )
    calibration = data["source"]["jobs"][0]["wall_ns"]
    print(
        f"\nAnchor_one charges {calibration / 1e6:.2f} ms of calibration from scratch."
    )
    rows = data["target"]["rows"]
    for m in ("anchor_one", "anchor"):
        replicas = [
            f for f, workers in rows[0][m]["routes"].items() if len(workers) > 1
        ]
        print(f"\n{m} replicated {', '.join(replicas) or 'no files'}.")
    worker_spreads(rows, METHODS)


def worker_spreads(rows, methods):
    print(
        "\nMedian worker spreads in ms, computed as the longest minus shortest time within a job. Phase sums include setup, call and teardown.\n"
    )
    print("| Method | Phase spread | Process spread | Process sum |")
    print("|:--|--:|--:|--:|")
    for m in methods:
        stats = []
        for row in rows:
            runs = row[m]["runs"]
            times = [r["process_ns"] for r in runs]
            phases = [sum(r["us"]) * 1000 for r in runs]
            stats.append(
                (max(phases) - min(phases), max(times) - min(times), sum(times))
            )
        print(
            f"| {m} | "
            + " | ".join(f"{median(c) / 1e6:.2f}" for c in zip(*stats))
            + " |"
        )


if __name__ == "__main__":
    render(read(Path(sys.argv[1])) if len(sys.argv) > 1 else archive())
