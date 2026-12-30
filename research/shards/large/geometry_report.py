"""Rebuild D47 assignments and compare assignment granularity."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from .geometry import METHODS, PANEL, SOURCE, TARGET
from .joint_report import HERE, read
from .joint_report import render as report


def archive():
    with gzip.open(HERE / "geometry.json.gz", "rt") as f:
        return json.load(f)


def render(data):
    report(
        data,
        panel=PANEL,
        old=SOURCE,
        new=TARGET,
        methods=METHODS,
        seed=2072,
        title="D47 · SciPy 1.15.2 → 1.16.0 joint assignment",
    )
    known = set(data["source"]["ids"])
    ids = data["target"]["ids"]
    rows = data["target"]["rows"]
    fresh = {i for i, n in enumerate(ids) if n not in known}
    print(
        f"\n{len(fresh)} new target IDs and {len(known - set(ids))} removed source IDs."
    )
    print(
        "\nExploratory phase time for IDs absent from history. Worker columns are medians in ms. Share is the median fraction of all worker phase time.\n"
    )
    print("| Method | Worker 0 | Worker 1 | Worker 2 | Share |")
    print("|:--|--:|--:|--:|--:|")
    for m in METHODS:
        costs = []
        for row in rows:
            job = row[m]
            parts = [
                sum(t for i, t in zip(shard, r["us"]) if i in fresh)
                for shard, r in zip(job["shards"], job["runs"])
            ]
            costs.append([*parts, sum(parts) / sum(sum(r["us"]) for r in job["runs"])])
        a, b, c, share = map(median, zip(*costs))
        print(
            f"| {m} | {a / 1000:.1f} | {b / 1000:.1f} | {c / 1000:.1f} | {share:.1%} |"
        )
    times = {}
    for row in rows:
        job = row["joint_one"]
        for shard, run in zip(job["shards"], job["runs"]):
            for i, t in zip(shard, run["us"]):
                if i in fresh:
                    times.setdefault(i, []).append(t)
    if times:
        peak = max(times, key=lambda i: median(times[i]))
        print(
            f"\nLargest median new-ID phase sum under joint_one — `{ids[peak]}` at {median(times[peak]) / 1000:.1f} ms."
        )


if __name__ == "__main__":
    render(read(Path(sys.argv[1])) if len(sys.argv) > 1 else archive())
