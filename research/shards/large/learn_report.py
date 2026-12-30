"""Offline audit for profile extraction and cross-release scheduling."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from statistics import median

from . import fresh_report, slack_report, stripe
from .combined_report import replay_stream, timing
from .forward_report import HERE, audit_job, check, verify_panel
from .frame import rebuild
from .learn import METHODS, STUDIES, encode, placement, summary
from .replica_report import bytes_plan, local_plan, lpt, planner


def archive(project):
    with gzip.open(HERE / f"learn_{project}.json.gz", "rt") as f:
        return json.load(f)


def previous(project):
    if project == "pooled":
        pairs = [slack_report.archive(name) for name in ("arithmetic", "conversion")]
        return {
            side: {
                k: pairs[0][side][k] + pairs[1][side][k] for k in ("ids", "outcomes")
            }
            for side in ("source", "target")
        }
    return fresh_report.archive("pandas" if project == "index" else "scipy")


def blocks(rows, seed, methods):
    if len(rows) != 7:
        raise ValueError("Incomplete blocks")
    rng = Random(seed)
    for row in rows:
        order = methods.copy()
        rng.shuffle(order)
        if list(row) != order:
            raise ValueError("Block drift")
        yield row


def verify_source(data, panel, seed):
    prior = data["source"]
    source = rebuild(prior)
    first = prior["jobs"][0]
    features = {f: [s] for f, s in first["sizes"].items()}
    ids = prior["ids"]
    for t in prior["jobs"]:
        if t["sizes"] != first["sizes"]:
            raise ValueError("Byte drift")
        audit_job(t, ids, bytes_plan(t, ids, panel), inline=True)
    for i, row in enumerate(
        blocks(prior["telemetry"], seed + 100, ["plain", "record"])
    ):
        for name, entry in row.items():
            t = entry["job"]
            if entry["wall_ns"] < t["wall_ns"]:
                raise ValueError("Uncharged telemetry")
            expected = replay_stream(ids, panel, "scout", features, t)
            audit_job(t, ids, expected, inline=True)
            if name == "record":
                result = summary(ids, panel, t)
                if i == 0 and encode(result) != encode(data["summary"]):
                    raise ValueError("Summary drift")
            elif any("protocol_us" in r for r in t["runs"]):
                raise ValueError("Instrumented control")
    return source


def verify(data, project):
    panel, old, new, seed = STUDIES[project]
    prior, target = data["source"], data["target"]
    refs = previous(project) if project != "graph" else None
    for side, versions in (("source", old), ("target", new)):
        d = data[side]
        verify_panel(d, panel, versions)
        if refs and any(d[k] != refs[side][k] for k in ("ids", "outcomes")):
            raise ValueError("Reference drift")
        check(d["oracle"], len(d["ids"]))
        if d["oracle_ns"] < d["oracle"]["process_ns"]:
            raise ValueError("Uncharged reference")
    source = verify_source(data, panel, seed)
    first = prior["jobs"][0]
    compact = data["summary"]
    routes = {
        "lpt": lpt(source),
        "adaptive": stripe.placement(source, [first], "adaptive"),
        **{m: placement(compact, m) for m in ("fixed", "learned")},
    }
    ids = target["ids"]
    for name in ("all", "one", "compact"):
        write, read = target["costs"][name]
        if read <= 0 or (write != 0 if name == "compact" else write <= 0):
            raise ValueError("Invalid profile cost")
    features = target["rows"][0]["scout"]["features"]
    for row in blocks(target["rows"], seed, METHODS):
        for m, t in row.items():
            if m == "median":
                expected = planner(source, ids, m)
            elif m == "scout":
                expected = replay_stream(ids, panel, m, features, t)
            else:
                if routes[m] != t["routes"] or not 0 < t["route_ns"] < t["publish_ns"]:
                    raise ValueError("Route drift")
                expected = local_plan(None, ids, "static", routes[m])
            audit_job(t, ids, expected, inline=True)
    return routes


def render(data, project):
    routes = verify(data, project)
    prior, target = data["source"], data["target"]
    source = prior["telemetry"]
    rows = target["rows"]
    first = prior["jobs"][0]["wall_ns"]
    full = sum(j["wall_ns"] for j in prior["jobs"])
    recorded = source[0]["record"]["wall_ns"]
    diff = [r["record"]["wall_ns"] - r["plain"]["wall_ns"] for r in source]
    print(
        "#",
        {
            "index": "D96 · pandas indexes",
            "numerical": "D97 · SciPy numerical methods",
            "graph": "D99 · NetworkX graph algorithms",
            "pooled": "D98 · pandas arithmetic and conversions",
        }[project],
    )
    print(
        f"\n{len(prior['ids'])} source cases and {len(target['ids'])} target cases. All 17 source and 42 target parallel jobs matched their serial references."
    )
    print(
        f"\nOne byte profile took {first / 1e6:.2f} ms and three took {full / 1e6:.2f} ms. First recorded scout took {recorded / 1e6:.2f} ms. Paired extra time for recording was {median(diff) / 1e6:.2f} ms [{min(diff) / 1e6:.2f}, {max(diff) / 1e6:.2f}]."
    )
    print(
        f"\nThe summary used {len(encode(data['summary']))} bytes. Loading it took {target['costs']['compact'][1] / 1e6:.3f} ms. Fixed and learned differed on {sum(v != routes['learned'][f] for f, v in routes['fixed'].items())} files."
    )
    print(
        "\nMedians in ms. Plan and process sum workers. Phase and residual use the longest worker. Spread is maximum minus minimum worker process time. Scratch charges prior jobs and profile I/O.\n"
    )
    print(
        "| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch | Spread |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|")
    for m in METHODS:
        key, calibration = (
            ("all", full)
            if m in ("median", "lpt")
            else ("one", first)
            if m == "adaptive"
            else ("compact", recorded)
            if m != "scout"
            else ("none", 0)
        )
        write, load = target["costs"].get(key, (0, 0))
        stats = []
        for row in rows:
            job = row[m]
            times = [r["process_ns"] for r in job["runs"]]
            stats.append(
                (
                    *timing(
                        {"jobs": [job], "wall_ns": job["wall_ns"]},
                        load,
                        calibration + write,
                    ),
                    max(times) - min(times),
                )
            )
        print(
            f"| {m} | "
            + " | ".join(f"{median(c) / 1e6:.2f}" for c in zip(*stats))
            + " |"
        )
    print("\nPaired warm ratios and wins for learned.\n")
    for m in METHODS[:-1]:
        ratios = [r[m]["wall_ns"] / r["learned"]["wall_ns"] for r in rows]
        print(
            f"* {m} / learned {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/7 wins."
        )


if __name__ == "__main__":
    project = sys.argv[1]
    render(
        {
            k: json.loads((Path(sys.argv[2]) / f"{k}.json").read_bytes())
            for k in ("source", "target", "summary")
        }
        if len(sys.argv) > 2
        else archive(project),
        project,
    )
