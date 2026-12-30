"""Reconstruct first-job phases, interval placements and all queue claims."""

import gzip
import json
import sys
from functools import partial
from pathlib import Path
from statistics import median

from .anchor_report import worker_spreads
from .frame import rebuild
from .manifest_report import protocol_breakdown
from .replica_report import HERE, audit, read, render_table
from .reserve import first, reconstruct, replay_partial
from .residual import PANELS, SCENARIOS, SEARCH, methods, route


def archive(project):
    with gzip.open(HERE / f"residual_{project}.json.gz", "rt") as f:
        return json.load(f)


def replay(source, ids, job, *, routes):
    return replay_partial(first(source), ids, job, routes)


def planners(project):
    return [
        m for m in methods(project) if m in SCENARIOS or m in ("indivisible", *SEARCH)
    ]


def verify(data, project):
    panel, old, new, seed = PANELS[project]
    source = rebuild(data["source"], include_phases=True)
    static = {m: route(source, m) for m in planners(project)}
    dynamic = {"reserve_one": partial(reconstruct, method="reserve_one")}
    for m, routes in static.items():
        if any(len(w) > 1 for w in routes.values()):
            dynamic[m] = partial(replay, routes=routes)
        elif any("trace" in row[m] for row in data["target"]["rows"]):
            raise ValueError("Unexpected shared queue")
    audit(
        data,
        panel,
        old,
        new,
        seed,
        methods=methods(project),
        static=static,
        dynamic=dynamic,
    )


def render(data, project):
    verify(data, project)
    title = {
        "groupby": "D63 · pandas groupby",
        "core": "D64R · NumPy core",
        "signal": "D66R · SciPy signal processing",
        "matrices": "D67 · SciPy sparse and dense matrices",
        "compile": "D65 · indivisible NumPy fixture replay",
    }[project]
    single = ("reserve_one", *planners(project))
    count = {5: "five", 6: "six", 9: "nine"}[len(single)]
    render_table(data, title, methods=methods(project), first_only=single)
    source = data["source"]
    rows = data["target"]["rows"]
    print(
        f"\nOne source job cost {source['jobs'][0]['wall_ns'] / 1e6:.2f} ms. The last {count} methods use only that job for placement and charge full history loading on first use."
    )
    protocol_breakdown(source)
    worker_spreads(rows, methods(project))
    print(
        "\nShared files and median summed claim time. Changed routes count files assigned to different worker sets than nominal.\n"
    )
    print("| Method | Shared file | Claims (ms) | Changed routes |")
    print("|:--|:--|--:|--:|")
    nominal = rows[0]["nominal"]["routes"]
    for m in single:
        routes = rows[0][m]["routes"]
        shared = [f for f, w in routes.items() if len(w) > 1]
        claims = (
            median(sum(r["dispatch_ns"] for r in row[m]["runs"]) for row in rows)
            if shared
            else 0
        )
        changes = sum(v != nominal[f] for f, v in routes.items())
        print(
            f"| {m} | {', '.join(shared) or 'none'} | {claims / 1e6:.2f} | {changes} |"
        )

    if "refine" in single:
        print(
            "\nFile assignment differences and paired wall ratios. Wins refer to the second method.\n"
        )
        for left, right in [
            ("indivisible", "crossing"),
            ("lpt_one", "local"),
            ("crossing", "refine"),
            ("local", "refine"),
        ]:
            changes = sum(
                rows[0][left]["routes"][f] != w
                for f, w in rows[0][right]["routes"].items()
            )
            ratios = [row[left]["wall_ns"] / row[right]["wall_ns"] for row in rows]
            print(
                f"* {left} / {right} — {changes} changed files, {median(ratios):.3f}×, {sum(x > 1 for x in ratios)}/7 wins."
            )
    if project in ("core", "compile"):
        item = data["target"]["ids"].index(
            "_core/tests/test_array_interface.py::test_cstruct"
        )
        print(
            "\nNative fixture position on its assigned worker. Median phase time includes compilation.\n"
        )
        print("| Method | First | Last | Phase time (ms) |")
        print("|:--|--:|--:|--:|")
        for m in single:
            observations = [
                (shard.index(item), len(shard), run["us"][shard.index(item)])
                for row in rows
                for shard, run in zip(row[m]["shards"], row[m]["runs"])
                if item in shard
            ]
            print(
                f"| {m} | {sum(i == 0 for i, n, t in observations)} | {sum(i == n - 1 for i, n, t in observations)} | {median(t for i, n, t in observations) / 1000:.2f} |"
            )


if __name__ == "__main__":
    project = sys.argv[1]
    render(read(Path(sys.argv[2])) if len(sys.argv) > 2 else archive(project), project)
