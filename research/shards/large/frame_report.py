"""Reconstruct DataFrame job histories and compare D34 warm and cold costs."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from statistics import median

from .forward_report import HERE, audit_rows, check, verify_panel
from .frame import METHODS, PANEL, SOURCE, TARGET, rebuild
from .inline_report import metrics, read
from .series_report import local_plan, planner, point, protocol_route, size_route


def recorded():
    with gzip.open(HERE / "frame.json.gz", "rt") as f:
        return json.load(f)


def bytes_plan(job, ids, project=PANEL):
    sizes = job["sizes"]
    if set(sizes) != set(project[1]) or any(
        type(n) is not int or n <= 0 for n in sizes.values()
    ):
        raise ValueError("Invalid byte counts")
    routes = size_route(sizes, project)
    if job["routes"] != routes or not 0 < job["route_ns"] < job["publish_ns"]:
        raise ValueError("Invalid byte route")
    return local_plan(None, ids, "static", routes)


def audit_history(data, project, old, new):
    prior, target = data["source"], data["target"]
    for panel, versions in ((prior, old), (target, new)):
        verify_panel(panel, project, versions)
        check(panel["oracle"], len(panel["ids"]))
        if panel["oracle_ns"] < panel["oracle"]["process_ns"]:
            raise ValueError("Invalid reference timing")
    source = rebuild(prior)
    for job in prior["jobs"]:
        if (
            job["shards"] != bytes_plan(job, prior["ids"], project)
            or job["sizes"] != prior["jobs"][0]["sizes"]
        ):
            raise ValueError("Source assignment drift")
        for run in job["runs"]:
            if (
                not 0
                < run["plan_ns"]
                < run["process_ns"]
                <= job["wall_ns"] - job["publish_ns"]
            ):
                raise ValueError("Uncharged source costs")
    if min(target["load_ns"], target["rebuild_ns"]) <= 0:
        raise ValueError("Missing history cost")
    return source


def audit(data):
    source = audit_history(data, PANEL, SOURCE, TARGET)
    target = data["target"]
    one = {"ids": source["ids"], "samples": source["samples"][:1]}
    routes = {
        "one": point(one),
        "point": point(source),
        "protocol_beam": protocol_route(source),
    }
    byte_target = target["rows"][0]["bytes"]

    def replay(profile, ids, m):
        if m == "bytes":
            return bytes_plan(byte_target, ids)
        if m in routes:
            return local_plan(
                one if m == "one" else profile,
                ids,
                "point" if m == "one" else m,
                routes[m],
            )
        return planner(profile, ids, m)

    audit_rows(
        source,
        target["ids"],
        target["rows"],
        Random(2059),
        METHODS,
        replay,
        inline_methods=METHODS,
    )
    for row in target["rows"]:
        if (
            row["bytes"]["sizes"] != byte_target["sizes"]
            or bytes_plan(row["bytes"], target["ids"]) != row["bytes"]["shards"]
        ):
            raise ValueError("Byte assignment drift")
        for m, map_ in routes.items():
            if (
                row[m]["routes"] != map_
                or not 0 < row[m]["route_ns"] < row[m]["publish_ns"]
            ):
                raise ValueError("Route drift")


def render(data):
    audit(data)
    prior, target = data["source"], data["target"]
    rows = target["rows"]
    jobs = [t["wall_ns"] for t in prior["jobs"]]
    cost = target["load_ns"] + target["rebuild_ns"]
    skips = sum(any(p[1] == "skipped" for p in phases) for phases in target["outcomes"])
    print("# D34 · pandas DataFrame transfer")
    print(
        f"\n{len(target['ids'])} target items including {skips} skips or expected failures. {len(set(prior['ids']).intersection(target['ids']))} exact matches."
    )
    print(
        f"\nPrior jobs took {', '.join(f'{v / 1e6:.2f}' for v in jobs)} ms. Loading and reassembly took {cost / 1e6:.2f} ms. Serial references took {prior['oracle_ns'] / 1e6:.1f} and {target['oracle_ns'] / 1e6:.1f} ms."
    )
    print(
        "\nMedians in ms. Preparation includes routing. Planner times sum concurrent calls. Item and residual times refer to the longest process."
    )
    print(
        "\n| Policy | Prepare | Plan sum | Items | Residual | Warm | First use | Scratch |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|--:|")
    for m in METHODS:
        setup = 0 if m in ("cyclic", "bytes") else cost
        scratch = setup + (0 if not setup else jobs[0] if m == "one" else sum(jobs))
        values = [metrics(r[m], setup)[1:] + [r[m]["wall_ns"] + scratch] for r in rows]
        print(
            "|", m, "|", " | ".join(f"{median(c) / 1e6:.2f}" for c in zip(*values)), "|"
        )
    print("\nPaired warm ratios, ranges and wins for the denominator.\n")
    for a, b in [
        *((m, "protocol_beam") for m in METHODS[:-1]),
        ("one", "point"),
        ("bytes", "one"),
        ("bytes", "point"),
    ]:
        ratios = [r[a]["wall_ns"] / r[b]["wall_ns"] for r in rows]
        print(
            f"* {a} / {b} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/7 wins."
        )


if __name__ == "__main__":
    render(read(Path(sys.argv[1])) if len(sys.argv) > 1 else recorded())
