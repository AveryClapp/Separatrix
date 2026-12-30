"""Validate D38 schedules and compare selective replication and protocol beam."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from .replica_report import HERE, audit, read, render_table
from .sklearn_transfer import PANEL, SOURCE, TARGET


def archive():
    with gzip.open(HERE / "sklearn.json.gz", "rt") as f:
        return json.load(f)


def render(data):
    audit(data, PANEL, SOURCE, TARGET, 2063)
    render_table(data, "D38 · scikit-learn preprocessing and metrics")
    rows = data["target"]["rows"]
    print("\nSecondary paired ratios, ranges and wins for protocol beam.\n")
    for m in ("median", "lpt"):
        ratios = [r[m]["wall_ns"] / r["protocol_beam"]["wall_ns"] for r in rows]
        print(
            f"* {m} / protocol beam {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/7 wins."
        )
    print("\n| File | LPT workers | Beam workers | Selective workers |")
    print("|:--|:--|:--|:--|")
    for f in PANEL[1]:
        workers = " | ".join(
            ", ".join(map(str, rows[0][m]["routes"][f]))
            for m in ("lpt", "protocol_beam", "selective")
        )
        print(f"| {f} | {workers} |")


if __name__ == "__main__":
    render(read(Path(sys.argv[1])) if len(sys.argv) > 1 else archive())
