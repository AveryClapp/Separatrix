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
from .residual import METHODS, PANELS, SCENARIOS, route


def archive(project):
    with gzip.open(HERE / f"residual_{project}.json.gz", "rt") as f:
        return json.load(f)


def replay(source, ids, job, *, routes):
    return replay_partial(first(source), ids, job, routes)


def verify(data, project):
    panel, old, new, seed = PANELS[project]
    source = rebuild(data["source"], include_phases=True)
    static = {m: route(source, m) for m in SCENARIOS}
    dynamic = {"reserve_one": partial(reconstruct, method="reserve_one")}
    for m, routes in static.items():
        if any(len(w) > 1 for w in routes.values()):
            dynamic[m] = partial(replay, routes=routes)
        elif any("trace" in row[m] for row in data["target"]["rows"]):
            raise ValueError("Unexpected shared queue")
    audit(data, panel, old, new, seed, methods=METHODS, static=static, dynamic=dynamic)


def render(data, project):
    verify(data, project)
    title = {"groupby": "D63 · pandas groupby", "core": "D64R · NumPy core"}[project]
    single = ("reserve_one", *SCENARIOS)
    render_table(data, title, methods=METHODS, first_only=single)
    source = data["source"]
    rows = data["target"]["rows"]
    print(
        f"\nOne source job cost {source['jobs'][0]['wall_ns'] / 1e6:.2f} ms. The last five methods use only that job for placement and charge full history loading on first use."
    )
    protocol_breakdown(source)
    worker_spreads(rows, METHODS)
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


if __name__ == "__main__":
    project = sys.argv[1]
    render(read(Path(sys.argv[2])) if len(sys.argv) > 2 else archive(project), project)
