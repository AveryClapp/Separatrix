"""Verify matched admission and reconstruct D141–144 paired comparisons."""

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
    with gzip.open(HERE / f"directory_{project}.json.gz", "rt") as f:
        return json.load(f)


def feedback(item):
    start = item["restore_ns"] + item["load_ns"]
    job = item["job"]
    error = min(v for run in job["runs"] for _, v in run.get("setup_ns", []))
    return start + first(job), start + error, start + literal_report.earliest(job)


def render(result, project):
    number, _, arms = design(project, False, grouped=True)
    if project == "mixed":
        # D144 stopped on a source failure before its first target.
        number = 147
    data = verify(result, project, grouped=True)
    rows = result["rows"]
    index = project == "index"
    times = timing_table(
        result,
        data,
        project,
        number,
        arms,
        "directory restore",
        "Directory and compact matched full and bound admission respectively.",
    )
    if project == "mixed":
        print("\nReplication only. [D144 stopped on a source failure](DIRECTORY.md).")
    measurements = {}
    for arm in arms:
        items = [r["targets"][arm] for r in rows]
        columns = [[t["restore_ns"] for t in items], *times[arm]]
        if index:
            columns.extend(zip(*(feedback(item) for item in items)))
        measurements[arm] = columns

    if index:
        print("""
Median time to feedback including restore and profile read in ms.
Every target preserved 18 failed calls and two setup errors.

| Arm | Failed call | Setup error | Either |
|:--|--:|--:|--:|""")
        for arm, columns in measurements.items():
            print(
                f"| {arm} | "
                + " | ".join(f"{median(c) / 1e6:.2f}" for c in columns[3:])
                + " |"
            )
    print(
        "\nPaired median savings and wins in seven blocks. A zero baseline has no ratio.\n"
    )
    titles = ["Restore", "Target", "Pair"]
    if index:
        titles.extend(("Failed call", "Setup error", "Either"))
    print("| Candidate | Control | " + " | ".join(titles) + " |")
    print("|:--|:--|" + "--:|" * len(titles))
    policy = "live_" if index else "single_"
    tests = [
        (policy + "directory", policy + "full"),
        (policy + "compact", policy + "bound"),
    ]
    extra = [
        (policy + "compact", policy + "directory"),
        (policy + "directory", "median_directory"),
    ]
    if project != "mixed":
        extra.extend(
            (policy + "compact", policy + control) for control in ("large", "none")
        )
    decisions = []
    for a, b in tests + extra:
        cells = []
        passed = True
        for title, candidate, baseline in zip(titles, measurements[a], measurements[b]):
            if not all(baseline):
                cells.append("—")
                continue
            wins, gain, _, _ = live.compare(baseline, candidate)
            cells.append(f"{gain:.2%} ({wins})")
            threshold = {"Restore": 0.20, "Target": 0.02, "Failed call": 0.05}.get(
                title
            )
            if threshold is not None:
                passed &= wins >= 4 and gain >= threshold
        print(f"| {a} | {b} | " + " | ".join(cells) + " |")
        if (a, b) in tests:
            decisions.append(f"{a} criterion {'met' if passed else 'missed'}.")
    print("\n" + " ".join(decisions))
    process_table(rows, arms)


if __name__ == "__main__":
    project = sys.argv[1]
    result = (
        archive(project)
        if len(sys.argv) == 2
        else json.loads(Path(sys.argv[2]).read_bytes())
    )
    render(result, project)
