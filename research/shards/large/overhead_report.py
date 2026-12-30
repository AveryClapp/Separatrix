"""Verify protocol-informed assignments and quantify source phase omissions."""

import gzip
import json
import sys
from pathlib import Path
from random import Random

from .groupby_report import HERE, audit_rows, local_plan, planner, positions, table
from .overhead import METHODS, beam, history, protocol_route, recorded


def archive():
    with gzip.open(HERE / "overhead.json.gz", "rt") as f:
        return json.load(f)


def replay(source, ids, method):
    if method == "beam":
        return local_plan(source, ids, "robust", beam(source))
    protocols = history(source, "protocol_us")
    if method == "protocol_beam":
        return local_plan(protocols, ids, method, protocol_route(protocols))
    return planner(protocols, ids, method)


def audit(rows):
    data = recorded()
    source = data["source"]
    audit_rows(
        source,
        data["target"]["ids"],
        rows,
        Random(2056),
        METHODS,
        replay,
        inline_methods=METHODS,
    )
    routes = {
        "beam": beam(source),
        "protocol_beam": protocol_route(history(source, "protocol_us")),
    }
    for row in rows:
        for m, expected in routes.items():
            t = row[m]
            if t["routes"] != expected or not 0 < t["route_ns"] < t["publish_ns"]:
                raise ValueError("Invalid route")
    return data, routes


def render(rows):
    data, routes = audit(rows)
    source = data["source"]
    print("# D31 · pricing per-item overhead in pandas groupby")
    print(
        f"\nRepeat on the same {len(data['target']['ids'])} target IDs. Cold adds {source['calibration_ns'] / 1e6:.1f} ms for profiled policies."
    )
    table(
        rows,
        positions(data["target"]["ids"]),
        source["calibration_ns"],
        routes,
        METHODS,
    )
    print(
        "\nFirst source observation, protocol duration minus phase sum. The skip column includes expected failures.\n"
    )
    print(
        "| File | Extra ms | Skips | Extra ms on skips | Beam workers | Protocol workers |"
    )
    print("|:--|--:|--:|--:|:--|:--|")
    obs = source["samples"][0]
    extra = [x - y for x, y in zip(obs["protocol_us"], obs["us"])]
    for f, idx in positions(source["ids"]).items():
        skipped = [
            i for i in idx if any(p[1] == "skipped" for p in source["outcomes"][i])
        ]
        workers = " | ".join(
            ", ".join(map(str, routes[m][f])) for m in ("beam", "protocol_beam")
        )
        print(
            f"| {f.split('/')[-1]} | {sum(extra[i] for i in idx) / 1000:.2f} | {len(skipped)} | {sum(extra[i] for i in skipped) / 1000:.2f} | {workers} |"
        )


if __name__ == "__main__":
    render(
        json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else archive()
    )
