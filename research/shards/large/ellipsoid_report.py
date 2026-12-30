"""D41. Transfer, amortization and assignment stability for pandas indexes."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from .ellipsoid import METHODS, PANEL, ROUTERS
from .frame import SOURCE, TARGET
from .replica_report import HERE, audit, read, render_table


def archive():
    with gzip.open(HERE / "ellipsoid.json.gz", "rt") as f:
        return json.load(f)


def render(data):
    audit(data, PANEL, SOURCE, TARGET, 2066, methods=METHODS, routers=ROUTERS)
    single = ("first", "ellipsoid")
    render_table(
        data, "D41 · pandas index transfer", methods=METHODS, first_only=single
    )
    prior, target = data["source"], data["target"]
    rows = target["rows"]
    calibration = prior["jobs"][0]["wall_ns"]
    print(
        f"\nFirst and ellipsoid each charge {calibration / 1e6:.2f} ms of calibration from scratch."
    )
    print("\nSecondary paired warm ratios, ranges and wins for robust.\n")
    for m in ("median", "lpt"):
        ratios = [row[m]["wall_ns"] / row["robust"]["wall_ns"] for row in rows]
        print(
            f"* {m} / robust {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/{len(rows)} wins."
        )
    print(
        "\nExploratory projections. First target job count beating each baseline assuming constant paired median savings and one shared profile load.\n"
    )
    print("| Method | vs bytes | vs cyclic |")
    print("|:--|--:|--:|")
    for m in METHODS[2:]:
        cost = (
            target["load_ns"]
            + target["rebuild_ns"]
            + (calibration if m in single else sum(j["wall_ns"] for j in prior["jobs"]))
        )
        counts = []
        for baseline in ("bytes", "cyclic"):
            gain = median(row[baseline]["wall_ns"] - row[m]["wall_ns"] for row in rows)
            counts.append(str(cost // gain + 1) if gain > 0 else "never")
        print(f"| {m} | " + " | ".join(counts) + " |")
    changed = sum(
        rows[0]["first"]["routes"][f] != rows[0]["ellipsoid"]["routes"][f]
        for f in PANEL[1]
    )
    print(f"\nThe risk term changed worker IDs for {changed} of {len(PANEL[1])} files.")


if __name__ == "__main__":
    render(read(Path(sys.argv[1])) if len(sys.argv) > 1 else archive())
