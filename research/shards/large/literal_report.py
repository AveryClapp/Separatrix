"""Verify both dependency replays, including setup error order and coverage."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median

from . import datetime_reference as dates
from . import dependency, series, stream
from .dependency_report import first
from .forward_report import HERE, audit_job, check, verify_panel
from .learn_report import blocks
from .literal import EXTENDED, METHODS, PANELS, rank
from .live import compare
from .series_report import local_plan, planner


def archive(project, fixtures=False):
    prefix = "fixture" if fixtures else "literal"
    with gzip.open(HERE / f"{prefix}_{project}.json.gz", "rt") as f:
        return json.load(f)


def events(run, nodes, failed, errors, start, stop):
    if run["execution"] != nodes:
        raise ValueError("Execution drift")
    pairs = []
    for key, expected in (("reports_ns", failed), ("setup_ns", errors)):
        stamps = run.get(key, [])
        if [n for n, _ in stamps] != [n for n in nodes if n in expected]:
            raise ValueError("Failure identity drift")
        pairs.extend(stamps)
    if any(type(t) is not int or not start < t < stop for _, t in pairs):
        raise ValueError("Invalid feedback timing")
    if [n for n, _ in sorted(pairs, key=lambda pair: pair[1])] != [
        n for n in nodes if n in failed or n in errors
    ]:
        raise ValueError("Failure order drift")


def reference(data, project):
    if project == "series":
        return dependency.recorded()["source"], dependency.FAILURES, set()
    source, target = data["source"], data["target"]
    if target["packages"] != dependency.PINS or source["ids"] != target["ids"]:
        raise ValueError("Reference drift")
    panel = PANELS[project][0]
    verify_panel(source, panel, dates.OLD)
    if project == "index":
        dates.check_index(source)
    samples = source["samples"]
    if len(samples) != 3 or source["calibration_ns"] < sum(
        t["process_ns"] for t in samples
    ):
        raise ValueError("Invalid calibration")
    for sample in samples:
        check(sample, len(source["ids"]))
        if len(sample["protocol_us"]) != len(sample["us"]) or any(
            t + 2 < phase for t, phase in zip(sample["protocol_us"], sample["us"])
        ):
            raise ValueError("Invalid protocol timings")
    failed, errors = dates.changed(
        source, target["outcomes"], extended=True, panel=panel
    )
    if project == "index" and (len(failed), len(errors)) != (18, 2):
        raise ValueError("Index failure count drift")
    if (failed, errors) != (target["failures"], target["errors"]):
        raise ValueError("Reference failures changed")
    repeat = target["repeat"]
    check(repeat, len(target["ids"]))
    events(repeat, target["ids"], set(failed), set(errors), 0, repeat["process_ns"])
    return source, set(failed), set(errors)


def verify(data, project, fixtures=False):
    panel, seed = PANELS[project]
    if data["versions"] != dependency.PINS or data["load_ns"] <= 0:
        raise ValueError("Environment or load drift")
    source, failed, errors = reference(data, project)
    ids = source["ids"]
    profiles = series.history(source, "protocol_us")
    initial = data["rows"][0]
    sizes = initial["bytes_first"]["sizes"]
    matches = initial["literal"]["matches"]
    if set(sizes) != set(panel[1]) or any(
        type(n) is not int or n <= 0 for n in sizes.values()
    ):
        raise ValueError("Invalid sizes")
    features = {f: [size] for f, size in sizes.items()}
    files = stream.order(panel, features, "stream_bytes")
    route = series.size_route(sizes, panel)
    static = local_plan(None, ids, "static", route)
    hybrid = planner(profiles, ids, "median")
    if fixtures:
        names = initial["fixture"]["fixtures"]
        if names != sorted(set(names)) or not set(matches) <= set(
            initial["fixture"]["matches"]
        ):
            raise ValueError("Invalid fixture metadata")
    for row in blocks(
        data["rows"], seed + 1000 * fixtures, EXTENDED if fixtures else METHODS
    ):
        for m, t in row.items():
            if m != "median" and not 0 < t["route_ns"] < t["publish_ns"]:
                raise ValueError("Missing planning cost")
            if m == "median":
                expected = hybrid
            elif m.startswith("bytes"):
                if t["sizes"] != sizes or t["routes"] != route:
                    raise ValueError("Byte drift")
                expected = static
            else:
                if t["features"] != features:
                    raise ValueError("Feature drift")
                order = files
                if m == "hint":
                    order = stream.prioritize(files, ids, "dateutil")
                if m == "literal":
                    if t["matches"] != matches:
                        raise ValueError("Literal drift")
                    order = rank(files, matches)
                if m == "fixture":
                    if (
                        t["fixtures"] != names
                        or t["matches"] != initial["fixture"]["matches"]
                    ):
                        raise ValueError("Fixture drift")
                    order = rank(files, t["matches"])
                expected = stream.replay(
                    ids, order, False, t["trace"], t["runs"], priority="dateutil"
                )
            audit_job(t, ids, expected, inline=True)
            for shard, run in zip(t["shards"], t["runs"]):
                nodes = [ids[i] for i in shard]
                if m == "bytes_first":
                    nodes.sort(key=lambda n: "dateutil" not in n)
                events(
                    run,
                    nodes,
                    failed,
                    errors,
                    t["publish_ns"] + run["plan_ns"],
                    t["wall_ns"],
                )
    return source, failed, errors


def earliest(t):
    return min(
        v
        for r in t["runs"]
        for key in ("reports_ns", "setup_ns")
        for _, v in r.get(key, [])
    )


def render(data, project, fixtures=False):
    source, failed, errors = verify(data, project, fixtures)
    methods = EXTENDED if fixtures else METHODS
    candidate = methods[-1]
    rows = data["rows"]
    number = (
        (117 if fixtures else 114)
        if project == "series"
        else (118 if fixtures else 116)
    )
    if project == "index":
        number = 120
    print(f"# D{number} · {project}")
    print(
        f"\nAll {7 * len(methods)} runs completed {len(source['ids']):,} cases with {len(failed)} failed calls and {len(errors)} setup errors. The {candidate} rule matched {len(rows[0][candidate]['matches'])} of {len(PANELS[project][0][1])} files."
    )
    print(
        f"\nMedians in ms. Any includes setup errors. Call is the first failed call. Plan sums workers. Scratch charges {source['calibration_ns'] / 1e6:.2f} ms calibration and {data['load_ns'] / 1e6:.2f} ms loading for hybrid (median) and hint.\n"
    )
    print(
        "| Method | Prepare | Plan | Any | Call | Wall | Scratch any | Scratch call | Scratch wall |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|--:|--:|")
    values = {}
    for m in methods:
        cost = (
            source["calibration_ns"] + data["load_ns"] if m in ("median", "hint") else 0
        )
        samples = []
        for row in rows:
            t = row[m]
            times = [earliest(t), first(t), t["wall_ns"]]
            samples.append(
                [
                    t["publish_ns"],
                    sum(r["plan_ns"] for r in t["runs"]),
                    *times,
                    *(v + cost for v in times),
                ]
            )
        values[m] = list(zip(*samples))
        print(
            f"| {m} | " + " | ".join(f"{median(v) / 1e6:.2f}" for v in values[m]) + " |"
        )
    print(f"\nPaired median time saved by {candidate} with wins out of seven.\n")
    print("| Baseline | Any | Call | Wall | Scratch call |")
    print("|:--|--:|--:|--:|--:|")
    passed = True
    for m in methods[:-1]:
        cells = []
        for k in (2, 3, 4, 6):
            wins, gain, _, _ = compare(values[m][k], values[candidate][k])
            cells.append(f"{gain:.2%} ({wins})")
            if m in ("bytes_first", "literal" if fixtures else "local"):
                if k == 3:
                    passed &= wins >= 4 and gain >= 0.05
                if k == 4:
                    passed &= gain >= -0.05
        print(f"| {m} | " + " | ".join(cells) + " |")
    print(f"\nPanel criterion {'met' if passed else 'missed'}.")


if __name__ == "__main__":
    project = sys.argv[1]
    fixtures = sys.argv[-1] == "--fixtures"
    args = sys.argv[2:-1] if fixtures else sys.argv[2:]
    data = (
        json.loads(Path(args[0]).read_bytes()) if args else archive(project, fixtures)
    )
    render(data, project, fixtures)
