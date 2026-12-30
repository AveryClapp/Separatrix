"""D148–152. Reconstruct the capture crossover and paired effects."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from . import live
from .directory_report import feedback
from .transfer_cache import design
from .transfer_report import HERE, process_table, timing_table, verify


def archive(project):
    with gzip.open(HERE / f"capture_{project}.json.gz", "rt") as f:
        return json.load(f)


def render(result, project):
    number, _, arms = design(project, False, capture=True)
    data = verify(result, project, capture=True)
    rows = result["rows"]
    index = project == "index"
    times = timing_table(
        result,
        data,
        project,
        number,
        arms,
        "empty capture",
        "All arms admitted identical files per block. Median denotes individual hybrid.",
    )
    print("""
Median totals across all workers per job. Empty fraction is
computed within each guarded job before taking the median.
Sections count nonempty stdout and stderr sections for the
current phase of each report.

| Arm | Empty | Fallback | Empty fraction | Sections |
|:--|--:|--:|--:|--:|""")
    for arm in arms:
        counts = []
        sections = []
        for row in rows:
            observations = [
                r["capture_guard"] for r in row["targets"][arm]["job"]["runs"]
            ]
            sections.append(sum(len(o["sections"]) for o in observations))
            if arm.endswith("_guard"):
                a, b = map(sum, zip(*(o["counts"] for o in observations)))
                counts.append((a, b, a / (a + b)))
        body = "— | — | —"
        if counts:
            a, b, fraction = map(median, zip(*counts))
            body = f"{a} | {b} | {fraction:.4%}"
        print(f"| {arm} | {body} | {median(sections)} |")
    titles = ["Target", "Pair"]
    if index:
        titles += ["Failed call", "Setup error", "Either"]
        print("""
Median feedback in ms including profile read and restore.
All targets reproduced 18 failed calls and two setup errors.

| Arm | Failed call | Setup error | Either |
|:--|--:|--:|--:|""")
        for arm in arms:
            columns = list(zip(*(feedback(row["targets"][arm]) for row in rows)))
            times[arm].extend(columns)
            print(
                f"| {arm} | "
                + " | ".join(f"{median(c) / 1e6:.2f}" for c in columns)
                + " |"
            )
    print("\nPaired median savings and wins out of seven.\n")
    print("| Candidate | Control | " + " | ".join(titles) + " |")
    print("|:--|:--|" + "--:|" * len(titles))
    hybrid, hybrid_guard, base, guard = arms
    for a, b in (
        (guard, base),
        (hybrid_guard, hybrid),
        (base, hybrid),
        (guard, hybrid_guard),
    ):
        cells = []
        for candidate, control in zip(times[a], times[b]):
            wins, gain, _, _ = live.compare(control, candidate)
            cells.append(f"{gain:.2%} ({wins})")
        print(f"| {a} | {b} | " + " | ".join(cells) + " |")
    wins, gain, _, _ = live.compare(times[base][0], times[guard][0])
    passed = (
        (wins >= 4 and gain >= 0.02)
        if project in ("mixed", "pooled")
        else gain >= -0.02
    )
    if index:
        passed &= live.compare(times[base][2], times[guard][2])[1] >= -0.05
    print(f"\nLive panel criterion {'met' if passed else 'missed'}.")
    process_table(rows, arms)


if __name__ == "__main__":
    project = sys.argv[1]
    render(
        archive(project)
        if len(sys.argv) == 2
        else json.loads(Path(sys.argv[2]).read_bytes()),
        project,
    )
