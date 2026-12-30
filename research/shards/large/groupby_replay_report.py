"""Recheck groupby file splitting using archived D30 source profiles."""

import gzip
import json
import sys
from pathlib import Path
from random import Random

from .groupby_replay import METHODS, history, recorded
from .groupby_report import HERE, audit_rows, local_plan, planner, positions, table
from .replica import lpt, selective
from .series import protocol_route


def archive():
    with gzip.open(HERE / "groupby_replay.json.gz", "rt") as f:
        return json.load(f)


def audit(rows):
    data = recorded()
    source = history(data["source"], "protocol_us")
    routes = {
        "lpt": lpt(source),
        "protocol_beam": protocol_route(source),
        "selective": selective(source),
    }

    def replay(profiles, ids, m):
        if m == "median":
            return planner(profiles, ids, m)
        return local_plan(
            profiles, ids, m if m == "protocol_beam" else "static", routes[m]
        )

    audit_rows(
        source,
        data["target"]["ids"],
        rows,
        Random(2062),
        METHODS,
        replay,
        inline_methods=METHODS,
    )
    for row in rows:
        for m, expected in routes.items():
            t = row[m]
            if t["routes"] != expected or not 0 < t["route_ns"] < t["publish_ns"]:
                raise ValueError("Route drift")
    return data, routes


def render(rows):
    data, routes = audit(rows)
    ids = data["target"]["ids"]
    groups = positions(ids)
    cost = data["source"]["calibration_ns"]
    print("# D37 · selective replication on pandas groupby")
    print(
        f"\n{len(ids)} target items on the D30 panel. Cold figures include {cost / 1e6:.1f} ms of source calibration."
    )
    table(rows, groups, cost, routes, METHODS)
    print(
        "\n| File | Items | LPT workers | Protocol beam workers | Selective workers |"
    )
    print("|:--|--:|:--|:--|:--|")
    for f, g in groups.items():
        workers = " | ".join(
            ", ".join(map(str, routes[m][f]))
            for m in ("lpt", "protocol_beam", "selective")
        )
        print(f"| {f.split('/')[-1]} | {len(g)} | {workers} |")


if __name__ == "__main__":
    render(
        json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else archive()
    )
