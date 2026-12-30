"""Reconstruct D24 predictions and compare the three held-variable arms."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from statistics import median

from .backend import METHODS, planner, prediction_ids
from .forward_report import HERE, audit_rows, read, stages


def archive():
    with gzip.open(HERE / "backend.json.gz", "rt") as f:
        return json.load(f)


def render(rows):
    pair = read()["scipy"]
    source = pair["source"]
    ids = pair["target"]["ids"]
    audit_rows(source, ids, rows, Random(2049), METHODS, planner)
    prior = set(source["ids"])
    mapped = prediction_ids(prior, ids)
    if len(set(mapped)) != len(ids):
        raise ValueError("Alias collision")
    cold = source["calibration_ns"]
    print("# D24 · SciPy 1.15.2 to 1.16.0 with backend labels")
    print(
        f"\nOf {len(ids)} target items, {len(prior.intersection(ids))} matched exactly and {len(prior.intersection(mapped))} matched after fallback."
    )
    print(
        f"\nTimes are medians in milliseconds. Cold includes {cold / 1e6:.1f} ms of prior calibration."
    )
    print(
        "\n| Policy | Collection | Planning | Items | Residual | Longest process | Warm | Cold |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|--:|")
    for method in METHODS:
        runs = [row[method] for row in rows]
        metrics = [[t["collect_ns"], *stages(t), cold + t["wall_ns"]] for t in runs]
        print(
            "|",
            method,
            "|",
            " | ".join(f"{median(col) / 1e6:.2f}" for col in zip(*metrics)),
            "|",
        )
    print(
        "\nPaired warm wall ratios with observed ranges and wins for the denominator.\n"
    )
    for i, j in [(0, 1), (0, 2), (1, 2)]:
        a, b = METHODS[i], METHODS[j]
        ratios = [r[a]["wall_ns"] / r[b]["wall_ns"] for r in rows]
        print(
            f"* {a} / {b} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/7 wins."
        )


if __name__ == "__main__":
    render(
        json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else archive()
    )
