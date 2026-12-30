"""Check D27 timing reconstruction against the D26 worker records."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from statistics import median

from .backend import planner
from .forward_report import HERE, audit_rows, check, verify_panel
from .inline_report import metrics
from .ndimage_report import archive
from .reuse import METHODS, NDIMAGE_PANEL, TARGET, reconstruct


def recorded():
    with gzip.open(HERE / "reuse.json.gz", "rt") as f:
        return json.load(f)


def audit(data):
    prior = archive()["target"]
    source = reconstruct(prior)
    verify_panel(data, NDIMAGE_PANEL, TARGET)
    check(data["oracle"], len(data["ids"]))
    if (
        min(data["load_ns"], data["rebuild_ns"]) <= 0
        or data["oracle_ns"] < data["oracle"]["process_ns"]
    ):
        raise ValueError("Missing costs")
    audit_rows(
        source,
        data["ids"],
        data["rows"],
        Random(2052),
        METHODS,
        planner,
        inline_methods=METHODS,
    )
    return prior


def render(data):
    prior = audit(data)
    ids = data["ids"]
    skips = sum(any(p[1] == "skipped" for p in phases) for phases in data["outcomes"])
    history = [r["cyclic"]["wall_ns"] for r in prior["rows"][:3]]
    rows = data["rows"]
    overhead = data["load_ns"] + data["rebuild_ns"]
    print("# D27 · reuse completed SciPy 1.16.0 jobs on 1.16.1")
    print(
        f"\n{len(ids)} items including {skips} skips or expected failures. {len(set(ids).intersection(prior['ids']))} exact timing matches."
    )
    print(
        f"\nPrior job costs in execution order were {', '.join(f'{t / 1e6:.2f}' for t in history)} ms."
    )
    print(
        f"\nArchive load {data['load_ns'] / 1e6:.2f} ms. Reassembly {data['rebuild_ns'] / 1e6:.2f} ms. Serial verification {data['oracle_ns'] / 1e6:.1f} ms."
    )
    print(
        "\nMedians in ms. First use includes loading and rebuilding history for profiled jobs. From scratch adds the required historical jobs."
    )
    print(
        "\n| Policy | Prepare | Plan sum | Items | Residual | Warm | First use | From scratch |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|--:|")
    for m in METHODS:
        cost = 0 if m == "cyclic" else overhead
        prior_cost = (
            0 if m == "cyclic" else history[0] if m == "first" else sum(history)
        )
        values = [
            metrics(r[m], cost)[1:] + [r[m]["wall_ns"] + cost + prior_cost]
            for r in rows
        ]
        print(
            "|",
            m,
            "|",
            " | ".join(f"{median(col) / 1e6:.2f}" for col in zip(*values)),
            "|",
        )
    print("\nPaired warm wall ratios, observed ranges and wins for the denominator.\n")
    for a, b in [
        ("median", "scenarios"),
        ("cyclic", "scenarios"),
        ("cyclic", "first"),
        ("cyclic", "median"),
        ("first", "median"),
    ]:
        ratios = [r[a]["wall_ns"] / r[b]["wall_ns"] for r in rows]
        print(
            f"* {a} / {b} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/7 wins."
        )


if __name__ == "__main__":
    render(
        json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else recorded()
    )
