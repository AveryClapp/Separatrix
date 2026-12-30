"""D49. Compare dispatch overhead and worker-local parallel test costs."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from .queue_report import HERE, read
from .queue_report import render as report
from .queue_sklearn import EXTRA, METHODS, PANEL, SOURCE, TARGET


def archive():
    with gzip.open(HERE / "queue_sklearn.json.gz", "rt") as f:
        return json.load(f)


def render(data):
    report(
        data,
        panel=PANEL,
        old=SOURCE,
        new=TARGET,
        methods=METHODS,
        seed=2074,
        routers=EXTRA,
        title="D49 · scikit-learn 1.8.0 → 1.9.0 online scheduling",
    )
    known = set(data["source"]["ids"])
    target = data["target"]
    ids = target["ids"]
    fresh = {i for i, n in enumerate(ids) if n not in known}
    skipped = sum(any(p[1] == "skipped" for p in target["outcomes"][i]) for i in fresh)
    print(
        f"\n{skipped} of the {len(fresh)} unmatched IDs were skips or expected failures. Exploratory median summed phase times in ms across workers, including fixture setup and teardown.\n"
    )
    print("| Method | All | Unmatched | Matched |")
    print("|:--|--:|--:|--:|")
    for m in METHODS:
        costs = []
        for row in target["rows"]:
            job = row[m]
            total = sum(sum(r["us"]) for r in job["runs"])
            new = sum(
                t
                for shard, r in zip(job["shards"], job["runs"])
                for i, t in zip(shard, r["us"])
                if i in fresh
            )
            costs.append((total, new, total - new))
        print(
            f"| {m} | "
            + " | ".join(f"{median(c) / 1000:.2f}" for c in zip(*costs))
            + " |"
        )

    print(
        "\nThree largest median unmatched phase sums under novelty, selected after measurement. Times in ms.\n"
    )
    print("| ID | Novelty | FIFO | Pool | Hybrid |")
    print("|:--|--:|--:|--:|--:|")
    medians = []
    for m in ("novelty", "fifo", "pool", "median"):
        samples = {i: [] for i in fresh}
        for row in target["rows"]:
            job = row[m]
            for shard, r in zip(job["shards"], job["runs"]):
                for i, t in zip(shard, r["us"]):
                    if i in samples:
                        samples[i].append(t)
        medians.append({i: median(ts) / 1000 for i, ts in samples.items()})
    for i in sorted(fresh, key=lambda i: (-medians[0][i], i))[:3]:
        print(f"| `{ids[i]}` | " + " | ".join(f"{v[i]:.2f}" for v in medians) + " |")


if __name__ == "__main__":
    render(read(Path(sys.argv[1])) if len(sys.argv) > 1 else archive())
