"""Replay D30 bounded routing from the three earlier pandas profiles."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from statistics import median

from .backend import planner
from .forward_report import HERE, audit_rows, verify_pair
from .groupby import METHODS, PANEL, SOURCE, TARGET, beam, whole
from .inline_report import metrics, read
from .route import local_plan, positions


def recorded():
    with gzip.open(HERE / "groupby.json.gz", "rt") as f:
        return json.load(f)


def replay(source, ids, method):
    if method == "whole":
        return local_plan(None, ids, "static", whole(source))
    if method == "beam":
        return local_plan(source, ids, "robust", beam(source))
    return planner(source, ids, method)


def audit(data):
    source, target = verify_pair(data, PANEL, SOURCE, TARGET)
    audit_rows(
        source,
        target["ids"],
        target["rows"],
        Random(2055),
        METHODS,
        replay,
        inline_methods=METHODS,
    )
    routes = {"beam": beam(source), "whole": whole(source)}
    for row in target["rows"]:
        for m, expected in routes.items():
            t = row[m]
            if t["routes"] != expected or not 0 < t["route_ns"] < t["publish_ns"]:
                raise ValueError("Invalid route")
    return routes


def table(rows, groups, cost, routes, methods):
    n = sum(map(len, groups.values()))
    print(
        "\nMedians in ms. Collected counts include replicas. Preparation includes routing. Worker planning sums concurrent calls. Items and residual refer to the longest process."
    )
    print(
        "\n| Policy | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | Cold |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|--:|--:|")
    for m in methods:
        collected = (
            sum(len(g) * len(routes[m][f]) for f, g in groups.items())
            if m in routes
            else 3 * n
        )
        values = [
            [
                r[m].get("route_ns", 0),
                *metrics(r[m], 0 if m in ("cyclic", "bytes") else cost)[1:],
            ]
            for r in rows
        ]
        print(
            "|",
            m,
            "|",
            collected,
            "|",
            " | ".join(f"{median(c) / 1e6:.2f}" for c in zip(*values)),
            "|",
        )
    print(
        f"\nPaired warm wall ratios with observed ranges and wins for {methods[-1]}.\n"
    )
    for m in methods[:-1]:
        ratios = [r[m]["wall_ns"] / r[methods[-1]]["wall_ns"] for r in rows]
        print(
            f"* {m} / {methods[-1]} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/7 wins."
        )


def render(data):
    routes = audit(data)
    source, target = data["source"], data["target"]
    rows = target["rows"]
    ids = target["ids"]
    groups = positions(ids)
    skips = sum(any(p[1] == "skipped" for p in phases) for phases in target["outcomes"])
    cost = source["calibration_ns"]
    print("# D30 · pandas groupby release transfer")
    print(
        f"\n{len(ids)} target items including {skips} skips or expected failures, {len(set(ids).intersection(source['ids']))} exact timing matches."
    )
    print(
        f"\nThree source profiles cost {cost / 1e6:.1f} ms. Serial target verification took {target['oracle_ns'] / 1e6:.1f} ms."
    )
    table(rows, groups, cost, routes, METHODS)
    print("\n| File | Items | Whole workers | Beam workers |")
    print("|:--|--:|:--|:--|")
    for f, g in groups.items():
        print(
            "|",
            f.split("/")[-1],
            "|",
            len(g),
            "|",
            " | ".join(", ".join(map(str, routes[m][f])) for m in ("whole", "beam")),
            "|",
        )


if __name__ == "__main__":
    render(read(Path(sys.argv[1])) if len(sys.argv) > 1 else recorded())
