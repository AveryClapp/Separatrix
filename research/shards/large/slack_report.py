"""Rebuild cold schedules and audit every private test and shared claim."""

import gzip
import json
import sys
from functools import partial
from pathlib import Path
from statistics import median

from .anchor_report import worker_spreads
from .entropy import route as proxy_route
from .frame import SOURCE, TARGET
from .queue_report import reconstruct as full_queue
from .replica_report import HERE, audit, read, render_table
from .reserve import reconstruct, replay_partial
from .slack import METHODS, PANELS, PARTIAL, PROXIES, route


def archive(project):
    with gzip.open(HERE / f"slack_{project}.json.gz", "rt") as f:
        return json.load(f)


def cold_replay(source, ids, job, *, routes):
    return replay_partial(None, ids, job, routes)


def verify(data, project):
    panel, seed = PANELS[project]
    rows = data["target"]["rows"]
    if len(rows) != 7:
        raise ValueError("Missing blocks")
    values = rows[0]["blend"]["features"]
    if {f: v[0] for f, v in values.items()} != rows[0]["bytes"]["sizes"]:
        raise ValueError("Byte size drift")
    static = {}
    dynamic = {
        "fifo": partial(full_queue, method="fifo"),
        "reserve_one": partial(reconstruct, method="reserve_one"),
    }
    for m in (*PROXIES, *PARTIAL):
        expected = (
            {f: v[:2] for f, v in values.items()} if m == "compressed" else values
        )
        if any(row[m]["features"] != expected for row in rows):
            raise ValueError("Feature drift")
        if m in PARTIAL:
            static[m] = route(expected, m, panel)
            dynamic[m] = partial(cold_replay, routes=static[m])
        else:
            static[m] = proxy_route(expected, m, panel)
    audit(
        data,
        panel,
        SOURCE,
        TARGET,
        seed,
        methods=METHODS,
        static=static,
        dynamic=dynamic,
    )
    return values


def render(data, project):
    values = verify(data, project)
    title = {
        "array": "D55 · pandas arrays",
        "window": "D56 · pandas windows and resampling",
    }[project]
    render_table(
        data,
        title,
        methods=METHODS,
        first_only=("reserve_one",),
        unprofiled=(*PROXIES, *PARTIAL, "fifo"),
    )
    rows = data["target"]["rows"]
    first = data["source"]["jobs"][0]["wall_ns"]
    print(
        f"\nReserve_one charges {first / 1e6:.2f} ms of calibration from scratch. Single and slack require no prior timings."
    )
    worker_spreads(rows, METHODS)
    ids = data["target"]["ids"]
    print(
        "\nLargest predicted private share across all workers and proxies. Measured share uses the median largest private worker phase sum divided by all phase time within each job. Claims sum worker lock times.\n"
    )
    print("| Method | Shared files | Batches | Claims (ms) | Predicted | Measured |")
    print("|:--|:--|--:|--:|--:|--:|")
    for m in (*PARTIAL, "reserve_one"):
        routes = rows[0][m]["routes"]
        shared = [f for f, v in routes.items() if len(v) > 1]
        peak = max(
            sum(v[c] for f, v in values.items() if routes[f] == [w])
            / sum(v[c] for v in values.values())
            for c in range(3)
            for w in range(3)
        )
        shares = []
        claims = []
        for row in rows:
            job = row[m]
            private = [
                sum(
                    t
                    for i, t in zip(shard, r["us"])
                    if ids[i].split("::", 1)[0] not in shared
                )
                for shard, r in zip(job["shards"], job["runs"])
            ]
            shares.append(max(private) / sum(sum(r["us"]) for r in job["runs"]))
            claims.append(sum(r["dispatch_ns"] for r in job["runs"]))
        print(
            f"| {m} | {', '.join(shared)} | {len(rows[0][m]['trace'])} | {median(claims) / 1e6:.2f} | {peak:.2%} | {median(shares):.2%} |"
        )


if __name__ == "__main__":
    project = sys.argv[1]
    if project not in PANELS:
        raise ValueError("Expected array or window")
    render(read(Path(sys.argv[2])) if len(sys.argv) > 2 else archive(project), project)
