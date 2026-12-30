"""Validate the D26 schedule and compare calibration costs to cyclic sharding."""

import gzip
import json
import sys
from math import ceil
from pathlib import Path
from random import Random
from statistics import median

from .backend import extended_ids, planner, prediction_ids
from .forward_report import HERE, audit_rows, verify_pair
from .inline import ND_METHODS, NDIMAGE_PANEL
from .inline_report import metrics, read


def archive():
    with gzip.open(HERE / "ndimage.json.gz", "rt") as f:
        return json.load(f)


def audit(data):
    source, target = verify_pair(data, NDIMAGE_PANEL)
    ids = target["ids"]
    if len(set(extended_ids(source["ids"], ids))) != len(ids):
        raise ValueError("Timing alias collision")
    audit_rows(
        source,
        ids,
        target["rows"],
        Random(2051),
        ND_METHODS,
        planner,
        inline_methods=ND_METHODS,
    )


def amortization(rows, method, cost):
    saving = median(r["cyclic"]["wall_ns"] - r[method]["wall_ns"] for r in rows)
    return str(ceil(cost / saving)) if saving > 0 else "none"


def render(data):
    audit(data)
    source, target = data["source"], data["target"]
    prior = set(source["ids"])
    ids = target["ids"]
    rows = target["rows"]
    skipped = sum(
        any(p[1] == "skipped" for p in phases) for phases in target["outcomes"]
    )
    cost = source["calibration_ns"]
    print("# D26 · SciPy ndimage release transfer")
    print(
        f"\n{len(ids)} target items including {skipped} skips or expected failures. Timing matches by exact ID, prefix removal and extended lookup were {len(prior.intersection(ids))}, {len(prior.intersection(prediction_ids(prior, ids)))} and {len(prior.intersection(extended_ids(prior, ids)))} respectively."
    )
    print(
        f"\nSource calibration {cost / 1e6:.1f} ms. Serial target reference {target['oracle_ns'] / 1e6:.1f} ms."
    )
    print(
        "\nMedians in milliseconds. Planning sums overlapping worker calls. Items and residual refer to the longest worker. Payback is estimated jobs versus cyclic."
    )
    print(
        "\n| Policy | Input preparation | Planning | Items | Residual | Warm | Cold | Payback |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|--:|")
    for m in ND_METHODS:
        values = [metrics(r[m], 0 if m == "cyclic" else cost)[1:] for r in rows]
        jobs = "—" if m == "cyclic" else amortization(rows, m, cost)
        print(
            "|",
            m,
            "|",
            " | ".join(f"{median(col) / 1e6:.3f}" for col in zip(*values)),
            "|",
            jobs,
            "|",
        )
    print(
        "\nPaired warm wall ratios with observed ranges and wins for the denominator.\n"
    )
    for a, b in [
        ("extended", "energy"),
        ("matched", "extended"),
        *(("cyclic", m) for m in ND_METHODS[1:]),
    ]:
        ratios = [r[a]["wall_ns"] / r[b]["wall_ns"] for r in rows]
        print(
            f"* {a} / {b} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/7 wins."
        )


if __name__ == "__main__":
    render(read(Path(sys.argv[1])) if len(sys.argv) > 1 else archive())
