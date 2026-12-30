"""Rebuild D36 prior vectors, maps and worker selections from archived jobs."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from statistics import median

from .frame_report import (
    HERE,
    audit_history,
    audit_rows,
    bytes_plan,
    local_plan,
    metrics,
    planner,
    protocol_route,
    read,
)
from .replica import METHODS, PANEL, SOURCE, TARGET, lpt, positions, selective


def archive():
    with gzip.open(HERE / "replica.json.gz", "rt") as f:
        return json.load(f)


def audit(
    data,
    panel=PANEL,
    old=SOURCE,
    new=TARGET,
    seed=2061,
    *,
    methods=METHODS,
    routers=None,
    static=None,
    split_profiles=None,
    joint_routers=None,
    dynamic=None,
):
    source = audit_history(data, panel, old, new)
    target = data["target"]
    routes = {
        "protocol_beam": protocol_route(source),
        "lpt": lpt(source),
        "selective": selective(source),
    }
    if routers:
        routes.update({m: route(source) for m, route in routers.items()})
    if static:
        routes.update(static)
    owners = {}
    for m, router in (joint_routers or {}).items():
        routes[m], owners[m] = router(source)
    split_profiles = split_profiles or {}
    byte_target = target["rows"][0]["bytes"]

    def replay(profile, ids, m):
        if m == "bytes":
            return bytes_plan(byte_target, ids, panel)
        if m in routes:
            if m in owners:
                return local_plan(owners[m], ids, "joint", routes[m])
            if m in split_profiles:
                return local_plan(
                    split_profiles[m](profile), ids, "protocol_beam", routes[m]
                )
            return local_plan(
                profile, ids, m if m == "protocol_beam" else "static", routes[m]
            )
        return planner(profile, ids, m)

    audit_rows(
        source,
        target["ids"],
        target["rows"],
        Random(seed),
        methods,
        replay,
        inline_methods=methods,
        dynamic=dynamic,
    )
    for row in target["rows"]:
        if (
            row["bytes"]["sizes"] != byte_target["sizes"]
            or bytes_plan(row["bytes"], target["ids"], panel) != row["bytes"]["shards"]
        ):
            raise ValueError("Byte assignment drift")
        for m, expected in routes.items():
            t = row[m]
            if t["routes"] != expected or not 0 < t["route_ns"] < t["publish_ns"]:
                raise ValueError("Route drift")


def render(data):
    audit(data)
    render_table(data, "D36 · NumPy lib transfer")


def render_table(
    data, title, *, methods=METHODS, first_only=(), unprofiled=(), acquisition=None
):
    prior, target = data["source"], data["target"]
    rows = target["rows"]
    groups = positions(target["ids"])
    cost = target["load_ns"] + target["rebuild_ns"]
    history = sum(t["wall_ns"] for t in prior["jobs"])
    skips = sum(any(p[1] == "skipped" for p in phases) for phases in target["outcomes"])
    print("#", title)
    print(
        f"\n{len(target['ids'])} target items including {skips} skips or expected failures. {len(set(prior['ids']).intersection(target['ids']))} exact matches."
    )
    print(
        f"\nThree source jobs took {history / 1e6:.2f} ms. Loading and reconstruction took {cost / 1e6:.2f} ms. Serial references took {prior['oracle_ns'] / 1e6:.2f} and {target['oracle_ns'] / 1e6:.2f} ms."
    )
    print(
        "\nMedians in ms. Collection counts include replicas. Preparation includes routing. Planning sums worker calls. Items and residual refer to the longest worker."
    )
    print(
        "\n| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|")
    for m in methods:
        t = rows[0][m]
        n = (
            sum(len(g) * len(t["routes"][f]) for f, g in groups.items())
            if "routes" in t
            else len(target["ids"]) * 3
        )
        cold = 0 if m in ("bytes", "cyclic", *unprofiled) else cost
        calibration = prior["jobs"][0]["wall_ns"] if m in first_only else history
        scratch = (acquisition or {}).get(m, calibration if cold else 0)
        values = [
            [
                r[m].get("route_ns", 0),
                *metrics(r[m], cold)[1:],
                r[m]["wall_ns"] + cold + scratch,
            ]
            for r in rows
        ]
        print(
            "|",
            m,
            "|",
            n,
            "|",
            " | ".join(f"{median(c) / 1e6:.2f}" for c in zip(*values)),
            "|",
        )
    candidate = methods[-1]
    label = "selective replication" if candidate == "selective" else candidate
    print(f"\nPaired warm ratios, ranges and wins for {label}.\n")
    for m in methods[:-1]:
        ratios = [r[m]["wall_ns"] / r[candidate]["wall_ns"] for r in rows]
        print(
            f"* {m} / {candidate} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/{len(rows)} wins."
        )


if __name__ == "__main__":
    render(read(Path(sys.argv[1])) if len(sys.argv) > 1 else archive())
