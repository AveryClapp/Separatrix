"""Verify D35 file maps and the effect of suppressing file replication."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from statistics import median

from .frame_report import HERE, audit_rows, bytes_plan, local_plan, metrics, point
from .intact import METHODS, TARGET, file_map, rebuild, recorded
from .route import positions


def archive():
    with gzip.open(HERE / "intact.json.gz", "rt") as f:
        return json.load(f)


def audit(data):
    if data["packages"] != TARGET or data["history_ns"] <= 0:
        raise ValueError("Invalid environment or costs")
    history = recorded()
    source = rebuild(history["source"])
    ids = history["target"]["ids"]
    routes = {m: file_map(source, m) for m in ("lpt", "intact")}
    routes["point"] = point(source)
    original = history["target"]["rows"][0]["bytes"]

    def replay(profiles, ids, m):
        if m == "bytes":
            return bytes_plan(original, ids)
        if m == "point":
            return local_plan(profiles, ids, m, routes[m])
        return local_plan(None, ids, "static", routes[m])

    audit_rows(
        source, ids, data["rows"], Random(2060), METHODS, replay, inline_methods=METHODS
    )
    for row in data["rows"]:
        if (
            row["bytes"]["sizes"] != original["sizes"]
            or bytes_plan(row["bytes"], ids) != row["bytes"]["shards"]
        ):
            raise ValueError("Byte map drift")
        for m, expected in routes.items():
            t = row[m]
            if t["routes"] != expected or not 0 < t["route_ns"] < t["publish_ns"]:
                raise ValueError("Route drift")
    return history


def render(data):
    history = audit(data)
    rows = data["rows"]
    groups = positions(history["target"]["ids"])
    prior = sum(j["wall_ns"] for j in history["source"]["jobs"])
    print("# D35 · whole-file scheduling on pandas DataFrame methods")
    print(
        f"\nRebuilding timing history from the D34 archive took {data['history_ns'] / 1e6:.2f} ms. Source jobs took {prior / 1e6:.2f} ms combined."
    )
    print(
        "\nMedians in ms. Preparation includes routing. Worker planning sums concurrent calls. Items and residual refer to the longest worker."
    )
    print(
        "\n| Method | Collected | Route | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|")
    for m in METHODS:
        cold = 0 if m == "bytes" else data["history_ns"]
        count = sum(len(g) * len(rows[0][m]["routes"][f]) for f, g in groups.items())
        values = [
            [
                r[m]["route_ns"],
                *metrics(r[m], cold)[1:],
                r[m]["wall_ns"] + cold + (prior if cold else 0),
            ]
            for r in rows
        ]
        print(
            "|",
            m,
            "|",
            count,
            "|",
            " | ".join(f"{median(c) / 1e6:.2f}" for c in zip(*values)),
            "|",
        )
    print("\nPaired warm ratios, ranges and wins for the denominator.\n")
    for a, b in [
        ("bytes", "intact"),
        ("point", "intact"),
        ("lpt", "intact"),
        ("point", "lpt"),
        ("bytes", "lpt"),
    ]:
        ratios = [r[a]["wall_ns"] / r[b]["wall_ns"] for r in rows]
        print(
            f"* {a} / {b} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/7 wins."
        )


if __name__ == "__main__":
    render(
        json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else archive()
    )
