"""Audit variable-width release transfers and attribute elapsed time."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from . import learn, live
from .transfer_cache import design
from .transfer_report import HERE, process_table, timing_table, verify

PANELS = ("pooled", "mixed", "graph", "numerical")


def archive(project):
    with gzip.open(HERE / f"elastic_{project}.json.gz", "rt") as f:
        return json.load(f)


def diagnostic(rows, data, project):
    choices = []
    point = []
    for row in rows:
        profile = learn.summary(
            data["source"]["ids"], live.STUDIES[project][0], row["observed"]["job"]
        )
        leader, release = live.dispatch(profile, "release")
        files, elastic = live.dispatch(profile, "elastic")
        if leader != files:
            raise ValueError("Unexpected queue change")
        choices.append((release, elastic))
        # Force all three vertices to equal the original 50 us per case.
        fixed = {f: [n, 50 * n, *rest] for f, (n, _, *rest) in profile.items()}
        point.append(live.dispatch(fixed, "elastic")[1])
    print("""
Leader widths in block order. Single and release use the same
width. Release and elastic immediately claim after the first file.

| Policy | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|:--|--:|--:|--:|--:|--:|--:|--:|""")
    for policy, sizes in zip(("Release", "Elastic"), zip(*choices)):
        print(f"| {policy} | " + " | ".join(map(str, sizes)) + " |")
    changed = sum(a != b for a, b in choices)
    print("| Fixed setup (offline) | " + " | ".join(map(str, point)) + " |")
    moved = sum(k != b for k, (_, b) in zip(point, choices))
    print(
        f"\nElastic changed width against release in {changed}/7 blocks. An exploratory replay with setup fixed at 50 µs per case changed the elastic decision in {moved}/7. No separate timing for that replay."
    )
    print("""
Live arms only. Medians in ms. Collection sums elapsed collection
time over workers. Copies counts collections beyond one per file.
Gap is the longest worker process minus the worker mean. These
quantities overlap with process time.

| Arm | Copies | Collection | Gap |
|:--|--:|--:|--:|""")
    for method in ("single", "release", "elastic"):
        values = []
        for row, widths in zip(rows, choices):
            job = row["targets"][method + "_stock"]["job"]
            collected = [t for run in job["runs"] for t in run["collect_ns"]]
            copies = len(collected) - len(job["features"])
            if copies != widths[int(method == "elastic")] - 1:
                raise ValueError("Unexpected collection count")
            workers = [run["process_ns"] for run in job["runs"]]
            gap = max(workers) - sum(workers) / len(workers)
            values.append((copies, sum(collected), gap))
        copies, collection, gap = map(median, zip(*values))
        print(f"| {method} | {copies} | {collection / 1e6:.2f} | {gap / 1e6:.2f} |")


def render(result, project):
    number, _, arms = design(project, False, instrument="elastic")
    data = verify(result, project, instrument="elastic")
    times = timing_table(
        result,
        data,
        project,
        number,
        arms,
        "stripe width",
        "Every arm uses the directory cutoff and upstream reporting.",
    )
    diagnostic(result["rows"], data, project)
    print("""
Paired median savings and wins out of seven. Range gives the
smallest and largest individual target savings.

| Candidate | Control | Target | Range | Pair |
|:--|:--|--:|--:|--:|""")
    hybrid, single, release, elastic = arms
    passed = True
    for a, b in [
        (elastic, hybrid),
        (elastic, single),
        (elastic, release),
        (release, single),
        (single, hybrid),
    ]:
        wins, gain, low, high = live.compare(times[b][0], times[a][0])
        pair_wins, pair, *_ = live.compare(times[b][1], times[a][1])
        print(
            f"| {a} | {b} | {gain:.2%} ({wins}) | {low:.2%} to {high:.2%} | {pair:.2%} ({pair_wins}) |"
        )
        if a == elastic:
            passed &= wins >= 4 and gain >= (0.05 if b == hybrid else 0.02)
    print(f"\nElastic criterion {'met' if passed else 'missed'}.")
    process_table(result["rows"], arms)


if __name__ == "__main__":
    panel = sys.argv[1]
    render(
        archive(panel)
        if len(sys.argv) == 2
        else json.loads(Path(sys.argv[2]).read_bytes()),
        panel,
    )
