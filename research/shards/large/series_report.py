"""Verify the pandas Series holdout and its file-size and point controls."""

import gzip
import json
import sys
from pathlib import Path
from random import Random

from .groupby_report import (
    HERE,
    audit_rows,
    local_plan,
    planner,
    positions,
    read,
    table,
    verify_pair,
)
from .series import (
    METHODS,
    PANEL,
    SOURCE,
    TARGET,
    history,
    point,
    protocol_route,
    size_route,
)


def recorded():
    with gzip.open(HERE / "series.json.gz", "rt") as f:
        return json.load(f)


def audit(data):
    source, target = verify_pair(data, PANEL, SOURCE, TARGET)
    protocols = history(source, "protocol_us")
    sizes = target["rows"][0]["bytes"]["sizes"]
    if set(sizes) != set(PANEL[1]) or any(
        type(n) is not int or n <= 0 for n in sizes.values()
    ):
        raise ValueError("Invalid file sizes")
    routes = {
        "bytes": size_route(sizes),
        "point": point(protocols),
        "protocol_beam": protocol_route(protocols),
    }

    def replay(source, ids, method):
        if method == "bytes":
            return local_plan(None, ids, "static", routes[method])
        if method in routes:
            return local_plan(source, ids, method, routes[method])
        return planner(source, ids, method)

    audit_rows(
        protocols,
        target["ids"],
        target["rows"],
        Random(2057),
        METHODS,
        replay,
        inline_methods=METHODS,
    )
    for row in target["rows"]:
        if row["bytes"]["sizes"] != sizes:
            raise ValueError("File size drift")
        for m, expected in routes.items():
            t = row[m]
            if t["routes"] != expected or not 0 < t["route_ns"] < t["publish_ns"]:
                raise ValueError("Invalid route")
    return routes


def render(data):
    routes = audit(data)
    source, target = data["source"], data["target"]
    groups = positions(target["ids"])
    skips = sum(any(p[1] == "skipped" for p in phases) for phases in target["outcomes"])
    cost = source["calibration_ns"]
    print("# D32R · pandas Series holdout")
    print(
        f"\n{len(target['ids'])} target items including {skips} skips or expected failures, {len(set(target['ids']).intersection(source['ids']))} exact timing matches."
    )
    print(
        f"\nThree source profiles cost {cost / 1e6:.1f} ms. Serial target verification took {target['oracle_ns'] / 1e6:.1f} ms."
    )
    table(target["rows"], groups, cost, routes, METHODS)
    print("\n| File | Items | Bytes workers | Point workers | Protocol beam workers |")
    print("|:--|--:|:--|:--|:--|")
    for f, g in groups.items():
        print(
            "|",
            f.split("/")[-1],
            "|",
            len(g),
            "|",
            " | ".join(
                ", ".join(map(str, routes[m][f]))
                for m in ("bytes", "point", "protocol_beam")
            ),
            "|",
        )


if __name__ == "__main__":
    render(read(Path(sys.argv[1])) if len(sys.argv) > 1 else recorded())
