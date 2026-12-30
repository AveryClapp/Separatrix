"""Verify decentralized worker plans and compute D25R paired wall times."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from statistics import median

from .backend import planner, prediction_ids
from .forward_report import HERE, audit_rows, verify_pair
from .inline import METHODS, PANEL


def read(folder=None):
    if folder is None:
        with gzip.open(HERE / "inline.json.gz", "rt") as f:
            return json.load(f)
    return {
        k: json.loads((folder / f"{k}.json").read_text()) for k in ("source", "target")
    }


def replay(source, ids, method):
    return planner(source, ids, "matched" if method == "standalone" else method)


def audit(data):
    source, target = verify_pair(data, PANEL)
    audit_rows(
        source,
        target["ids"],
        target["rows"],
        Random(2050),
        METHODS,
        replay,
        inline_methods=METHODS[1:],
    )


def metrics(t, cold):
    slow = max(t["runs"], key=lambda r: r["process_ns"])
    items = sum(slow["us"]) * 1000
    planning = t["plan_ns"] if "plan_ns" in t else sum(r["plan_ns"] for r in t["runs"])
    residual = slow["process_ns"] - items - slow.get("plan_ns", 0)
    return [
        t.get("collect_ns", 0),
        t.get("publish_ns", 0),
        planning,
        items,
        residual,
        t["wall_ns"],
        t["wall_ns"] + cold,
    ]


def render(data):
    audit(data)
    source, target = data["source"], data["target"]
    prior = set(source["ids"])
    ids = target["ids"]
    mapped = prediction_ids(prior, ids)
    cold = source["calibration_ns"]
    skipped = sum(
        any(x[1] == "skipped" for x in phases) for phases in target["outcomes"]
    )
    print("# D25R · SciPy FFT worker placement")
    print(
        f"\n{len(ids)} target items with {skipped} skipped or expected failures. Timing matches totaled {len(prior.intersection(ids))} before and {len(prior.intersection(mapped))} after backend fallback."
    )
    print(
        f"\nSource calibration {cold / 1e6:.1f} ms. Serial verification reference {target['oracle_ns'] / 1e6:.1f} ms."
    )
    print(
        "\nMedians in milliseconds. Planning sums all planner calls. Items and residual refer to the longest worker. Inline planning overlaps across workers."
    )
    print(
        "\n| Method | Separate collection | Publish | Planning | Items | Residual | Warm | Cold |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|--:|")
    for m in METHODS:
        values = [metrics(r[m], cold) for r in target["rows"]]
        print(
            "|", m, "|", " | ".join(f"{median(c) / 1e6:.2f}" for c in zip(*values)), "|"
        )
    print(
        "\nPaired warm wall ratios with observed ranges and wins for the denominator.\n"
    )
    for a, b in [
        ("standalone", "matched"),
        ("hybrid", "matched"),
        ("matched", "scenario"),
    ]:
        ratios = [r[a]["wall_ns"] / r[b]["wall_ns"] for r in target["rows"]]
        print(
            f"* {a} / {b} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/7 wins."
        )


if __name__ == "__main__":
    render(read(Path(sys.argv[1]) if len(sys.argv) > 1 else None))
