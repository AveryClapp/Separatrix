"""Recheck D29 against the known D28 target IDs and D27 training records."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from statistics import median

from .route import STATIC, TARGET, local_plan, reconstruct, recorded, route
from .route_report import HERE, archive, audit_rows, metrics, replay
from .static import METHODS


def read():
    with gzip.open(HERE / "static.json.gz", "rt") as f:
        return json.load(f)


def plan(source, ids, method):
    if method == "static":
        return local_plan(None, ids, method, STATIC)
    return replay(source, ids, method)


def audit(data):
    if data["packages"] != TARGET or data["overhead_ns"] <= 0:
        raise ValueError("Missing environment or costs")
    prior = recorded()
    source = reconstruct(prior)
    target = archive()
    audit_rows(
        source,
        target["ids"],
        data["rows"],
        Random(2054),
        METHODS,
        plan,
        inline_methods=METHODS,
    )
    routes = route(source)
    for r in data["rows"]:
        for m, expected in (("static", STATIC), ("routed", routes)):
            if (
                r[m]["routes"] != expected
                or not 0 < r[m]["route_ns"] < r[m]["publish_ns"]
            ):
                raise ValueError("Invalid routing record")
    return sum(r["cyclic"]["wall_ns"] for r in prior["rows"][:3])


def render(data):
    history = audit(data)
    rows = data["rows"]
    print("# D29 · static versus learned routing on the D28 panel")
    print(
        f"\nMedians in ms. Rebuilding history cost {data['overhead_ns'] / 1e6:.2f} ms. The prior jobs took {history / 1e6:.2f} ms together."
    )
    print(
        "\n| Policy | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|--:|")
    for m in METHODS:
        cost = data["overhead_ns"] if m == "routed" else 0
        values = [
            metrics(r[m], cost)[1:]
            + [r[m]["wall_ns"] + cost + (history if m == "routed" else 0)]
            for r in rows
        ]
        print(
            "|", m, "|", " | ".join(f"{median(c) / 1e6:.2f}" for c in zip(*values)), "|"
        )
    print("\nPaired warm ratios, ranges and wins for the denominator.\n")
    for a, b in [("static", "routed"), ("cyclic", "static"), ("cyclic", "routed")]:
        ratios = [r[a]["wall_ns"] / r[b]["wall_ns"] for r in rows]
        print(
            f"* {a} / {b} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/7 wins."
        )


if __name__ == "__main__":
    render(json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else read())
