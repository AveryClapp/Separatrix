"""Audit Series execution order, the three expected failure IDs and detection times."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from statistics import median

from .dependency import FAILURES, METHODS, PINS, history, protocol_route, recorded
from .series_report import HERE, audit_rows, local_plan, planner


def archive():
    with gzip.open(HERE / "dependency.json.gz", "rt") as f:
        return json.load(f)


def audit(data, *, methods=METHODS, seed=2058, static=None, dynamic=None):
    if data["versions"] != PINS:
        raise ValueError("Dependency drift")
    source = recorded()["source"]
    ids = source["ids"]
    protocols = history(source, "protocol_us")
    routes = protocol_route(protocols)

    def replay(profile, ids, m):
        if static and m in static:
            return local_plan(profile, ids, "static", static[m])
        if m.startswith("median"):
            return planner(profile, ids, "median")
        return local_plan(profile, ids, "protocol_beam", routes)

    audit_rows(
        protocols,
        ids,
        data["rows"],
        Random(seed),
        methods,
        replay,
        inline_methods=methods,
        dynamic=dynamic,
    )
    for row in data["rows"]:
        for m, t in row.items():
            if not m.startswith("median") and m not in (dynamic or {}):
                expected = routes if m.startswith("protocol") else static[m]
                if t["routes"] != expected or not 0 < t["route_ns"] < t["publish_ns"]:
                    raise ValueError("Route drift")
            seen = []
            for shard, run in zip(t["shards"], t["runs"]):
                nodes = [ids[i] for i in shard]
                if m.endswith("_first"):
                    nodes.sort(key=lambda n: "dateutil" not in n)
                if nodes != run["execution"]:
                    raise ValueError("Order drift")
                failures = [n for n in nodes if n in FAILURES]
                if failures != [n for n, _ in run["reports_ns"]]:
                    raise ValueError("Failure identity drift")
                times = [v for _, v in run["reports_ns"]]
                if times != sorted(times) or any(
                    not t["publish_ns"] + run["plan_ns"] < v < t["wall_ns"]
                    for v in times
                ):
                    raise ValueError("Invalid feedback timing")
                seen.extend(failures)
            if set(seen) != FAILURES:
                raise ValueError("Missing failure")
    return source


def first(t):
    return min(v for r in t["runs"] for _, v in r["reports_ns"])


def render(data):
    source = audit(data)
    cost = source["calibration_ns"]
    rows = data["rows"]
    print("# D33 · pandas 2.3.2 with python-dateutil 4.0.0")
    print(
        f"\n{len(source['ids'])} items per job. All 28 jobs reproduced all three expected failures. Source profiles cost {cost / 1e6:.1f} ms."
    )
    print(
        "\nMedian milliseconds. Detection measures the first failed call report inside pytest. Cold includes calibration. All jobs ran through completion."
    )
    print(
        "\n| Method | Prepare | Plan sum | First failure | Wall | Cold failure | Cold wall |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|")
    for m in METHODS:
        runs = [r[m] for r in rows]
        values = [
            [
                t["publish_ns"],
                sum(w["plan_ns"] for w in t["runs"]),
                first(t),
                t["wall_ns"],
                cost + first(t),
                cost + t["wall_ns"],
            ]
            for t in runs
        ]
        print(
            "|", m, "|", " | ".join(f"{median(c) / 1e6:.2f}" for c in zip(*values)), "|"
        )
    print(
        "\nPaired original / dependency-first warm ratios, ranges and dependency-first wins.\n"
    )
    for m in ("median", "protocol_beam"):
        for label, fn in (("detection", first), ("wall", lambda t: t["wall_ns"])):
            ratios = [fn(r[m]) / fn(r[m + "_first"]) for r in rows]
            print(
                f"* {m} {label} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/7 wins."
            )


if __name__ == "__main__":
    render(
        json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else archive()
    )
