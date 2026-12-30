"""Replay import order, collisions, feedback timestamps and job comparisons."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from . import literal_report, live
from .dependency_report import first
from .transfer_cache import design
from .transfer_report import HERE, process_table, timing_table, verify


def archive(project):
    with gzip.open(HERE / f"prefetch_{project}.json.gz", "rt") as f:
        return json.load(f)


def render(result, project):
    number, _, arms = design(project, False, overlap=True)
    data = verify(result, project, overlap=True)
    rows = result["rows"]
    times = timing_table(
        result,
        data,
        project,
        number,
        arms,
        "overlapped restore",
        "For background arms Restore includes launch and residual overhead only. File counts exclude collisions.",
    )
    print("""
Background medians in ms. Residual includes join, shutdown and
unattributed coordinator time. Background overlaps worker elapsed
time. Collisions show median and maximum existing destinations.

| Arm | Launch | Background | Residual | Collisions | Maximum |
|:--|--:|--:|--:|--:|--:|""")
    for arm in arms:
        items = [r["targets"][arm] for r in rows]
        if "launch_ns" not in items[0]:
            continue
        launch = median(t["launch_ns"] for t in items)
        duration = median(t["background_ns"] for t in items)
        residual = median(t["restore_ns"] - t["launch_ns"] for t in items)
        counts = [len(t["collisions"]) for t in items]
        print(
            f"| {arm} | {launch / 1e6:.2f} | {duration / 1e6:.2f} | {residual / 1e6:.2f} | {median(counts)} | {max(counts)} |"
        )
    index = project == "index"
    if index:
        print("""
Feedback medians in ms including launch and read, excluding join
after completion. Every target kept 18 failures and two setup errors.

| Arm | First failed call | First setup error | First of either |
|:--|--:|--:|--:|""")
        for arm in arms:
            samples = []
            for r in rows:
                t = r["targets"][arm]
                start = t.get("launch_ns", t["restore_ns"]) + t["load_ns"]
                job = t["job"]
                error = min(
                    v for run in job["runs"] for _, v in run.get("setup_ns", [])
                )
                samples.append(
                    [
                        start + first(job),
                        start + error,
                        start + literal_report.earliest(job),
                    ]
                )
            columns = list(zip(*samples))
            times[arm].extend(columns)
            print(
                f"| {arm} | "
                + " | ".join(f"{median(c) / 1e6:.2f}" for c in columns)
                + " |"
            )
    print("\nPaired median savings and wins in seven blocks.\n")
    titles = ["Target", "Pair"]
    if index:
        titles += ["Failed call", "Setup error", "Either"]
    print("| Candidate | Control | " + " | ".join(titles) + " |")
    print("|:--|:--|" + "--:|" * len(titles))
    p = "live_" if index else "single_"
    early = p + "early"
    serial = p + "compact"
    lexical = p + "lexical"

    def passes(a, b, i, limit):
        wins, gain, _, _ = live.compare(times[b][i], times[a][i])
        return wins >= 4 and gain >= limit

    for a, b in [
        (early, serial),
        (early, lexical),
        (lexical, serial),
        (early, p + "full"),
        (early, "median_early"),
    ]:
        cells = []
        for left, right in zip(times[a], times[b]):
            wins, gain, _, _ = live.compare(right, left)
            cells.append(f"{gain:.2%} ({wins})")
        print(f"| {a} | {b} | " + " | ".join(cells) + " |")
    passed = passes(early, serial, 0, 0.02) and (
        not index or passes(early, serial, 2, 0.05)
    )
    order = passes(early, lexical, 0, 0.02)
    print(
        f"\nOverlap criterion {'met' if passed else 'missed'}. Order criterion {'met' if order else 'missed'}."
    )
    process_table(rows, arms)


if __name__ == "__main__":
    project = sys.argv[1]
    render(
        archive(project)
        if len(sys.argv) == 2
        else json.loads(Path(sys.argv[2]).read_bytes()),
        project,
    )
