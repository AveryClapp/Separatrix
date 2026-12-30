"""Reconstruct D28 routing and worker assignments from the prior release."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from statistics import median

from .backend import planner
from .forward_report import HERE, audit_rows, check, verify_panel
from .inline_report import metrics
from .route import (
    METHODS,
    NDIMAGE_PANEL,
    TARGET,
    local_plan,
    positions,
    reconstruct,
    recorded,
    route,
)


def archive():
    with gzip.open(HERE / "route.json.gz", "rt") as f:
        return json.load(f)


def replay(source, ids, method):
    if method in ("routed", "robust"):
        return local_plan(source, ids, method, route(source))
    return planner(source, ids, method)


def audit(data):
    prior = recorded()
    source = reconstruct(prior)
    routes = route(source)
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
        Random(2053),
        METHODS,
        replay,
        inline_methods=METHODS,
    )
    for row in data["rows"]:
        for m in ("routed", "robust"):
            t = row[m]
            if t["routes"] != routes or not 0 < t["route_ns"] < t["publish_ns"]:
                raise ValueError("Invalid route")
    return prior, routes


def render(data):
    prior, routes = audit(data)
    ids = data["ids"]
    skips = sum(any(p[1] == "skipped" for p in phases) for phases in data["outcomes"])
    rows = data["rows"]
    history = sum(r["cyclic"]["wall_ns"] for r in prior["rows"][:3])
    overhead = data["load_ns"] + data["rebuild_ns"]
    groups = positions(ids)
    collected = sum(len(g) * len(routes[f]) for f, g in groups.items())
    print("# D28 · routing SciPy ndimage files before collection")
    print(
        f"\n{len(ids)} target items, {skips} skipped or expected failures. Worker collections totaled {collected} items with routing and {3 * len(ids)} without routing.\n"
    )
    for f, workers in routes.items():
        print(f"* `{f}`, worker indices {', '.join(map(str, workers))}")
    print(
        f"\nHistory {history / 1e6:.2f} ms. Loading and reconstruction {overhead / 1e6:.2f} ms. Serial verification {data['oracle_ns'] / 1e6:.2f} ms."
    )
    print(
        "\nMedians in milliseconds. Preparation includes routing. Planner times sum concurrent worker calls. Items and residual describe the longest worker."
    )
    print(
        "\n| Policy | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|--:|--:|")
    for m in METHODS:
        values = []
        for r in rows:
            t = r[m]
            cold = overhead if m != "cyclic" else 0
            values.append(
                [
                    t.get("route_ns", 0),
                    *metrics(t, cold)[1:],
                    t["wall_ns"] + cold + (history if m != "cyclic" else 0),
                ]
            )
        print(
            "|", m, "|", " | ".join(f"{median(c) / 1e6:.2f}" for c in zip(*values)), "|"
        )
    print("\nPaired warm ratios, observed ranges and wins for the denominator.\n")
    for a, b in [
        ("median", "routed"),
        ("cyclic", "routed"),
        ("routed", "robust"),
        ("median", "robust"),
    ]:
        ratios = [r[a]["wall_ns"] / r[b]["wall_ns"] for r in rows]
        print(
            f"* {a} / {b} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/7 wins."
        )


if __name__ == "__main__":
    render(
        json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else archive()
    )
