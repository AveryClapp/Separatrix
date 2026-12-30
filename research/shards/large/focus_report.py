"""Reconstruct D60 placements and replay first failure and completion."""

import gzip
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import median

from .focus import COLD, METHODS, PANEL, focus, placement
from .replay_report import HERE
from .replay_report import render as report


def archive():
    with gzip.open(HERE / "focus.json.gz", "rt") as f:
        return json.load(f)


def render(data):
    rows = data["rows"]
    if len(rows) != 7:
        raise ValueError("Missing blocks")
    sizes = rows[0]["bytes"]["sizes"]
    matches = rows[0]["focus"]["matches"]
    values = rows[0]["expanded_first"]["features"]
    if {f: v[0] for f, v in values.items()} != sizes or any(
        row["expanded_first"]["features"] != values
        or any(
            row[m]["sizes"] != sizes or row[m]["matches"] != matches
            for m in ("focus", "focus_first")
        )
        for row in rows
    ):
        raise ValueError("Focus feature drift")
    route = focus(sizes, matches)
    report(
        data,
        methods=METHODS,
        seed=2085,
        extra_routes={
            "focus": route,
            "focus_first": route,
            "expanded_first": placement(values, "expanded", PANEL),
        },
        unprofiled=COLD,
        title="D60 · dependency-aware collection",
        comparisons=[("focus_first", METHODS[:-1])],
    )
    print(f"\nSource matches include {', '.join(matches) or 'no files'}.")
    ratios = [r["focus_first"]["wall_ns"] / r["bytes_first"]["wall_ns"] for r in rows]
    print(
        f"Median paired focus_first / bytes_first completion ratio was {median(ratios):.3f}×."
    )
    print("\nItems collected per worker in index order.\n")
    for m in ("bytes_first", "expanded_first", "focus_first"):
        print(f"* {m} — {', '.join(str(len(s)) for s in rows[0][m]['shards'])}.")

    print(
        "\nFirst failed call by worker and file, with ties resolved by worker index.\n"
    )
    for m in ("bytes_first", "expanded_first", "focus", "focus_first"):
        counts = Counter()
        for row in rows:
            _, worker, file = min(
                (t, w, n.split("::")[0])
                for w, run in enumerate(row[m]["runs"])
                for n, t in run["reports_ns"]
            )
            counts[worker, file] += 1
        for (worker, file), count in sorted(counts.items()):
            print(f"* {m} — worker {worker}, {file}, {count}/{len(rows)} blocks.")


if __name__ == "__main__":
    render(
        json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else archive()
    )
