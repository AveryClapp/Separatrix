"""D50–51. Audit batching, assignment logs and paired setup outcomes."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from .family import (
    GROUPED,
    METHODS,
    PANEL,
    QUEUES,
    SCI,
    SCI_NEW,
    SCI_OLD,
    SOURCE,
    TARGET,
    TRANSFER,
)
from .queue_report import HERE, read
from .queue_report import render as report

PREFIX = "metrics/tests/test_classification.py::test_classification_metric_division_by_zero_nan_validation"


def archive(scipy=False):
    name = "family_scipy" if scipy else "family"
    with gzip.open(HERE / f"{name}.json.gz", "rt") as f:
        return json.load(f)


def phase_costs(job, fresh, focus):
    workers = set()
    selected = unmatched = total = 0
    for w, (shard, run) in enumerate(zip(job["shards"], job["runs"])):
        for i, t in zip(shard, run["us"]):
            total += t
            if i in fresh:
                unmatched += t
            if i in focus:
                workers.add(w)
                selected += t
    return (
        len(workers),
        selected / 1000,
        unmatched / 1000,
        (total - unmatched) / 1000,
        total / 1000,
        job["wall_ns"] / 1e6,
    )


def shifts(target, known):
    """Show where saved time reappears among previously seen IDs."""
    ids = target["ids"]
    differences = {i: [] for i, n in enumerate(ids) if n in known}
    for row in target["rows"]:
        times = []
        for m in ("novelty", "family"):
            job = row[m]
            times.append(
                {
                    i: t
                    for shard, r in zip(job["shards"], job["runs"])
                    for i, t in zip(shard, r["us"])
                }
            )
        for i, values in differences.items():
            values.append((times[1][i] - times[0][i]) / 1000)
    print(
        "\nExploratory matched cases with the largest median increases under family. Each value is family minus novelty in ms.\n"
    )
    print("| Matched ID | Median increase | Range |")
    print("|:--|--:|--:|")
    for i in sorted(differences, key=lambda i: -median(differences[i]))[:4]:
        values = differences[i]
        name = ids[i].replace("|", "&#124;")
        print(
            f"| `{name}` | {median(values):.2f} | [{min(values):.2f}, {max(values):.2f}] |"
        )


def render(data, scipy=False):
    methods = TRANSFER if scipy else METHODS
    report(
        data,
        panel=SCI if scipy else PANEL,
        old=SCI_OLD if scipy else SOURCE,
        new=SCI_NEW if scipy else TARGET,
        methods=methods,
        seed=2076 if scipy else 2075,
        routers=None if scipy else GROUPED,
        queues=QUEUES,
        title="D51 · SciPy 1.16.0 → 1.17.0 parameter families"
        if scipy
        else "D50 · scikit-learn parameter families",
    )
    known = set(data["source"]["ids"])
    target = data["target"]
    fresh = {i for i, n in enumerate(target["ids"]) if n not in known}
    focus = set()
    if not scipy:
        expected = {f"{PREFIX}[scoring{i}]" for i in range(3)}
        focus = {i for i in fresh if target["ids"][i] in expected}
        if len(focus) != 3:
            raise ValueError("Missing registered scoring cases")
    print(
        "\nMedian summed phase times in ms across workers. Positive paired savings favor family over novelty.\n"
    )
    print("| Measure | Novelty | Family | Median paired savings | Range |")
    print("|:--|--:|--:|--:|:--|")
    series = {
        m: list(zip(*(phase_costs(row[m], fresh, focus) for row in target["rows"])))
        for m in ("novelty", "family")
    }
    labels = [
        "Scoring workers",
        "Scoring cases",
        "Unmatched IDs",
        "Matched IDs",
        "All IDs",
        "Job wall",
    ]
    for i, label in enumerate(labels):
        if scipy and i < 2:
            continue
        left, right = series["novelty"][i], series["family"][i]
        delta = [a - b for a, b in zip(left, right)]
        print(
            f"| {label} | {median(left):.2f} | {median(right):.2f} | {median(delta):.2f} | [{min(delta):.2f}, {max(delta):.2f}] |"
        )

    shifts(target, known)


if __name__ == "__main__":
    transfer = sys.argv[1] == "scipy"
    if sys.argv[1] not in ("sklearn", "scipy"):
        raise ValueError("Expected sklearn or scipy")
    render(
        read(Path(sys.argv[2])) if len(sys.argv) > 2 else archive(transfer), transfer
    )
