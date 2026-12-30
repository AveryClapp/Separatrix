"""Audit D42 failure detection and compare warm and scratch latencies."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from .dependency_report import HERE, audit, first, history, recorded
from .replay import METHODS, PANEL, placement, size_route


def archive():
    with gzip.open(HERE / "replay.json.gz", "rt") as f:
        return json.load(f)


def verify(data, *, methods=METHODS, seed=2067, dynamic=None, extra_routes=None):
    if data["load_ns"] <= 0 or len(data["rows"]) != 7:
        raise ValueError("Missing history cost or blocks")
    sizes = data["rows"][0]["bytes"]["sizes"]
    if set(sizes) != set(PANEL[1]) or any(
        type(n) is not int or n <= 0 for n in sizes.values()
    ):
        raise ValueError("Invalid byte counts")
    for row in data["rows"]:
        if any(row[m]["sizes"] != sizes for m in ("bytes", "bytes_first")):
            raise ValueError("File size drift")
    robust = placement(history(recorded()["source"], "protocol_us"))
    cold = size_route(sizes, PANEL)
    routes = {
        "robust": robust,
        "robust_first": robust,
        "bytes": cold,
        "bytes_first": cold,
    }
    if extra_routes:
        routes.update(extra_routes)
    return audit(data, methods=methods, seed=seed, static=routes, dynamic=dynamic)


def render(
    data,
    *,
    methods=METHODS,
    seed=2067,
    dynamic=None,
    title="D42 · time to first failure on pandas Series",
    comparisons=None,
    extra_routes=None,
    unprofiled=(),
):
    source = verify(
        data, methods=methods, seed=seed, dynamic=dynamic, extra_routes=extra_routes
    )
    rows = data["rows"]
    load = data["load_ns"]
    calibration = source["calibration_ns"]
    print("#", title)
    print(
        f"\n{len(source['ids'])} items per job. All {len(rows) * len(methods)} jobs reproduced the three expected failures. History loading and reconstruction took {load / 1e6:.2f} ms. Calibration took {calibration / 1e6:.2f} ms."
    )
    print(
        "\nMedians in ms. Preparation includes routing. Plan sums worker calls. Detection starts at job launch and ends at the first failed call report. Scratch adds loading and calibration for history methods.\n"
    )
    print(
        "| Method | Route | Prepare | Plan | Detection | Wall | Scratch detection | Scratch wall |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|--:|")
    for m in methods:
        cost = 0 if m.startswith("bytes") or m in unprofiled else load + calibration
        values = []
        for row in rows:
            t = row[m]
            values.append(
                [
                    t.get("route_ns", 0),
                    t["publish_ns"],
                    sum(r["plan_ns"] for r in t["runs"]),
                    first(t),
                    t["wall_ns"],
                    cost + first(t),
                    cost + t["wall_ns"],
                ]
            )
        print(
            f"| {m} | "
            + " | ".join(f"{median(c) / 1e6:.2f}" for c in zip(*values))
            + " |"
        )
    print("\nPaired warm detection ratios, ranges and candidate wins.\n")
    for candidate, controls in comparisons or (
        ("bytes_first", METHODS[:-1]),
        ("robust_first", ["median_first", "protocol_beam_first"]),
    ):
        for m in controls:
            ratios = [first(row[m]) / first(row[candidate]) for row in rows]
            print(
                f"* {m} / {candidate} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/{len(rows)} wins."
            )


if __name__ == "__main__":
    render(
        json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else archive()
    )
