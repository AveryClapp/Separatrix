"""D74. Replay the constrained search and verify the three failure reports."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from .prefix import METHODS, costs, objective, placement, prefix
from .replay_report import HERE, history, recorded
from .replay_report import render as report


def archive():
    with gzip.open(HERE / "prefix.json.gz", "rt") as f:
        return json.load(f)


def render(data):
    source = history(recorded()["source"], "protocol_us")
    original = placement(source)
    routes = prefix(source)
    work = costs(source, "dateutil")
    before = objective(original, work)
    after = objective(routes, work)
    if after > before or 100 * after[1] > 105 * before[1]:
        raise ValueError("Invalid constrained search")
    report(
        data,
        methods=METHODS,
        seed=2099,
        extra_routes={"prefix": routes, "prefix_first": routes},
        title="D74 · prior dependency match placement",
        comparisons=[("prefix_first", METHODS[:-1])],
    )
    print("\nPredicted maxima in ms, excluding common startup.\n")
    print("| Method | Through matches | All tests | Worker item counts |")
    print("|:--|--:|--:|:--|")
    rows = data["rows"]
    for m, score in [("robust_first", before), ("prefix_first", after)]:
        counts = ", ".join(str(len(s)) for s in rows[0][m]["shards"])
        print(f"| {m} | {score[0] / 1000:.2f} | {score[1] / 1000:.2f} | {counts} |")
    ratios = [r["prefix_first"]["wall_ns"] / r["robust_first"]["wall_ns"] for r in rows]
    print(
        f"\nPaired median prefix_first / robust_first full wall was {median(ratios):.3f}×."
    )


if __name__ == "__main__":
    render(
        json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else archive()
    )
