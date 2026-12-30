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


def archive(project, instrument="capture"):
    with gzip.open(HERE / f"{instrument}_{project}.json.gz", "rt") as f:
        return json.load(f)


def render(result, project, instrument="capture"):
    number, _, arms = design(project, False, instrument=instrument)
    data = verify(result, project, instrument=instrument)
    rows = result["rows"]
    index = project == "index"
    times = timing_table(
        result,
        data,
        project,
        number,
        arms,
        "empty capture" if instrument == "capture" else "JUnit event fusion",
        "All arms admitted identical files per block. Median denotes individual hybrid.",
    )
    if instrument == "junit":
        print("""
Median case counts and summed XML validation time over three workers.
Validation runs in the coordinator and is included in target wall.

| Arm | Cases | Fused triples | XML check (ms) |
|:--|--:|--:|--:|""")
        for arm in arms:
            totals = []
            for row in rows:
                runs = row["targets"][arm]["job"]["runs"]
                totals.append(
                    [
                        sum(r["junit"][k] for r in runs)
                        for k in ("cases", "fused", "check_ns")
                    ]
                )
            total, fused, check = map(median, zip(*totals))
            print(f"| {arm} | {total} | {fused} | {check / 1e6:.2f} |")
    else:
        capture_table(rows, arms)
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


def capture_table(rows, arms):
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


if __name__ == "__main__":
    project = sys.argv[1]
    instrument = "junit" if sys.argv[-1] == "--junit" else "capture"
    paths = sys.argv[2:-1] if instrument == "junit" else sys.argv[2:]
    render(
        json.loads(Path(paths[0]).read_bytes())
        if paths
        else archive(project, instrument),
        project,
        instrument,
    )
