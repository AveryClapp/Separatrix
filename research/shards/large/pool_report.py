"""D40. Audit the intervention and separate local from end-to-end costs."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from .pool import METHODS, PAIR, PANEL, ROUTERS, SOURCE, TARGET
from .replica_report import HERE, audit, read, render_table


def archive():
    with gzip.open(HERE / "pool.json.gz", "rt") as f:
        return json.load(f)


def stages(job, ids):
    """Account each phase sum once and retain process elapsed time."""
    rfe = [
        i for i, n in enumerate(ids) if n.startswith(PAIR[1] + "::test_rfe_cv_n_jobs[")
    ]
    mutual = [
        i
        for i, n in enumerate(ids)
        if n.startswith(PAIR[0] + "::test_mutual_info_n_jobs[")
    ]
    if len(rfe) != 1 or not mutual or max(mutual) >= rfe[0]:
        raise ValueError("Unexpected parallel test identifiers or order")
    times = {}
    for shard, run in zip(job["shards"], job["runs"]):
        times.update(zip(shard, run["us"]))
    worker = job["routes"][PAIR[1]][0]
    return (
        times[rfe[0]] * 1000,
        sum(times[i] for i in mutual) * 1000,
        job["runs"][worker]["process_ns"],
        sum(r["process_ns"] for r in job["runs"]),
        job["wall_ns"],
    )


def render(data):
    audit(data, PANEL, SOURCE, TARGET, 2065, methods=METHODS, routers=ROUTERS)
    for job in data["source"]["jobs"]:
        if job["routes"][PAIR[0]] != job["routes"][PAIR[1]]:
            raise ValueError("Source pair separated")
    render_table(data, "D40 · scikit-learn 1.7.2 → 1.8.0", methods=METHODS)
    target = data["target"]
    rows = target["rows"]
    print(
        "\nPaired intervention in ms. Positive differences favor grouping. Worker sum counts concurrent process time.\n"
    )
    print("| Measure | Apart | Pool | Median paired difference | Range | Pool wins |")
    print("|:--|--:|--:|--:|:--|--:|")
    separate, together = [
        list(zip(*(stages(row[m], target["ids"]) for row in rows)))
        for m in ("apart", "pool")
    ]
    labels = (
        "RFE parallel test",
        "Mutual information parallel tests",
        "RFE worker",
        "Worker sum",
        "Wall",
    )
    for name, left, right in zip(labels, separate, together):
        delta = [(a - b) / 1e6 for a, b in zip(left, right)]
        print(
            f"| {name} | {median(left) / 1e6:.2f} | {median(right) / 1e6:.2f} | {median(delta):.2f} | [{min(delta):.2f}, {max(delta):.2f}] | {sum(x > 0 for x in delta)}/{len(delta)} |"
        )
    known = set(data["source"]["ids"])
    new = [i for i, n in enumerate(target["ids"]) if n not in known]
    skipped = sum(any(p[1] == "skipped" for p in target["outcomes"][i]) for i in new)
    print(
        f"\nExploratory transfer diagnostics. {len(new)} new IDs including {skipped} skips or expected failures. {len(known) - len(target['ids']) + len(new)} source IDs disappeared."
    )
    print(
        "\nMedian worker sums and paired warm ratios for ungrouped robust placement.\n"
    )
    print("| Control | Worker sum (ms) | Control / robust | Robust wins |")
    print("|:--|--:|--:|--:|")
    for m in METHODS:
        total = median(sum(run["process_ns"] for run in row[m]["runs"]) for row in rows)
        ratios = [row[m]["wall_ns"] / row["robust"]["wall_ns"] for row in rows]
        wins = "—" if m == "robust" else f"{sum(x > 1 for x in ratios)}/{len(rows)}"
        print(f"| {m} | {total / 1e6:.2f} | {median(ratios):.3f}× | {wins} |")
    print("\n| File | Robust | Apart | Pool |")
    print("|:--|--:|--:|--:|")
    for f in PANEL[1]:
        workers = " | ".join(str(rows[0][m]["routes"][f][0]) for m in ROUTERS)
        print(f"| {f} | {workers} |")


if __name__ == "__main__":
    render(read(Path(sys.argv[1])) if len(sys.argv) > 1 else archive())
