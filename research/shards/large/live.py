"""D104–108. Prioritize large uncertain files, then let workers pull."""

import gzip
import json
import sys
from fractions import Fraction
from functools import partial
from importlib.metadata import version
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from . import chain, filter_cache, learn_report, mixed, stream
from .combined_report import replay_stream, timing
from .forward_report import HERE, audit_job, check
from .frame import rebuild
from .learn import ROOT, encode
from .learn import STUDIES as PRIOR
from .replica import run_job
from .replica_report import planner
from .run import execute

STUDIES = {**PRIOR, "mixed": mixed.STUDY}
METHODS = ["median", "scout", "single", "robust"]


def box(profile):
    """Maximize each work share over independent file intervals (D135)."""
    low, high, setup = {}, {}, {}
    for f, row in profile.items():
        n, c = row[:2]
        small, large = sorted((50 * n, min(c, 500 * n)))
        low[f] = sum(row[2:4]) + small
        high[f] = max(2 * max(row[2:4]), 3 * max(row[4:])) + large
        setup[f] = large
    base = sum(low.values())
    shares = {f: Fraction(high[f], base - low[f] + high[f]) for f in profile}
    files = sorted(profile, key=shares.get, reverse=True)
    leader = files[0]
    others = base - low[leader]
    residues = profile[leader][4:]
    total = sum(residues)
    largest = high[leader] - total + max(residues)
    average = (1 + Fraction(2 * setup[leader], others + total + setup[leader])) / 3
    split = max(shares[files[1]], Fraction(largest, others + high[leader]), average)
    return files, split < max(Fraction(1, 3), shares[leader])


def dispatch(profile, method):
    if method in ("release", "elastic"):
        from .elastic import width

        files, split = dispatch(profile, "single")
        return files, (3 if split else 1) if method == "release" else width(
            profile, files[0]
        )
    if method in ("front", "anchor"):
        from .anchor_order import place

        return place(profile, *dispatch(profile, "single"), method)
    if len(profile) < 4 or method not in ("single", "robust", "box", "intact"):
        raise ValueError("Invalid live model")
    for row in profile.values():
        if (
            len(row) != 7
            or any(type(v) is not int or v < 0 for v in row)
            or row[0] == 0
            or sum(row[2:4]) != sum(row[4:])
        ):
            raise ValueError("Invalid residue sums")
    if method in ("box", "intact"):
        order, split = box(profile)
        return order, split and method == "box"
    scenarios = []
    for observed in range(1 + int(method == "robust")):
        setup = {}
        costs = {}
        for f, row in profile.items():
            n, c = row[:2]
            setup[f] = min(c, 500 * n) if observed else 50 * n
            costs[f] = sum(row[2:4]) + setup[f]
        total = sum(costs.values())
        if total:
            scenarios.append((costs, setup, total))

    def share(f):
        return max(Fraction(costs[f], total) for costs, _, total in scenarios)

    files = sorted(profile, key=share, reverse=True)
    first = files[0]
    intact = max(Fraction(1, 3), share(first))
    split = Fraction()
    for costs, setup, total in scenarios:
        largest = max(
            max(costs[f] for f in files[1:]), max(profile[first][4:]) + setup[first]
        )
        split = max(
            split, Fraction(max(3 * largest, total + 2 * setup[first]), 3 * total)
        )
    return files, split < intact


def history(project, result):
    if project == "mixed":
        data = result["history"]
        mixed.verify(data)
        return data
    data = learn_report.archive(project)
    learn_report.verify(data, project)
    return data


def measure(base, project, folder, *, methods=METHODS, seed_offset=300, prior=None):
    panel, _, target, seed = STUDIES[project]
    packages = {p: version(p) for p in target}
    if packages != target:
        raise ValueError("Target drift")
    result = (
        {"history": mixed.read(folder)} if project == "mixed" and prior is None else {}
    )
    data = prior if prior is not None else history(project, result)
    ref = chain.reference(data)
    oracle = execute(base, panel)
    if any(oracle[k] != v for k, v in ref.items()):
        raise ValueError("Reference drift")
    path = base / "profile.json"
    full = base / "all.json"
    vectors = rebuild(data["source"])
    start = clock()
    full.write_bytes(encode(vectors))
    if project == "mixed":
        result["write_ns"] = clock() - start
    rng = Random(seed + seed_offset)
    rows = []
    for i in range(7):
        path.write_bytes(encode(chain.profile(data, panel, i)))
        order = methods.copy()
        rng.shuffle(order)
        row = {}
        for name in order:
            m = name.removeprefix("cached_")
            if m == "scout":
                job = stream.trial(base, ref, m, panel, filter_cache=m != name)
                load = 0
            else:
                source = full if m == "median" else path
                start = clock()
                profile = json.loads(source.read_bytes())
                load = clock() - start
                if m == "median":
                    job = run_job(base, profile, ref, m, panel)
                else:
                    job = stream.trial(
                        base,
                        ref,
                        "stream_bytes",
                        panel,
                        dispatch=partial(dispatch, profile, m),
                        filter_cache=m != name,
                    )
            row[name] = {"job": job, "load_ns": load}
        rows.append(row)
        print(i, flush=True)
    return {**result, "packages": packages, "oracle": oracle, "rows": rows}


def verify(result, project, *, methods=METHODS, seed_offset=300, prior=None):
    panel, _, target, seed = STUDIES[project]
    data = prior if prior is not None else history(project, result)
    ref = chain.reference(data)
    ids = ref["ids"]
    if result["packages"] != target or any(
        result["oracle"][k] != v for k, v in ref.items()
    ):
        raise ValueError("Reference drift")
    check(result["oracle"], len(ids))
    if project == "mixed":
        if type(result["write_ns"]) is not int or result["write_ns"] <= 0:
            raise ValueError("Missing write cost")
        features = result["rows"][0]["scout"]["job"]["features"]
    else:
        features = data["target"]["rows"][0]["scout"]["features"]
    baseline = planner(rebuild(data["source"]), ids, "median")
    for i, row in enumerate(
        learn_report.blocks(result["rows"], seed + seed_offset, methods)
    ):
        compact = chain.profile(data, panel, i)
        for name, record in row.items():
            m = name.removeprefix("cached_")
            t = record["job"]
            filter_cache.audit_counts(t, m != name)
            load = record["load_ns"]
            if type(load) is not int or load < 0 or (m == "scout") != (load == 0):
                raise ValueError("Profile load drift")
            if m == "scout":
                expected = replay_stream(ids, panel, m, features, t)
            elif m == "median":
                expected = baseline
            else:
                if t["features"] != features or not 0 < t["route_ns"] < t["publish_ns"]:
                    raise ValueError("Live feature drift")
                files, shared = dispatch(compact, m)
                expected = stream.replay(ids, files, shared, t["trace"], t["runs"])
            audit_job(t, ids, expected, inline=True)
    return data


def compare(left, right):
    if len(left) != 7 or len(right) != 7:
        raise ValueError("Incomplete pairs")
    savings = [(a - b) / a for a, b in zip(left, right)]
    return sum(x > 0 for x in savings), median(savings), min(savings), max(savings)


def render(result, project):
    data = verify(result, project)
    panel = STUDIES[project][0]
    prior = data["source"]
    profiles = [chain.profile(data, panel, i) for i in range(7)]
    orders = {m: [dispatch(p, m) for p in profiles] for m in ("single", "robust")}
    changed = sum(a != b for a, b in zip(orders["single"], orders["robust"]))
    print(f"# D{104 + list(STUDIES).index(project)} · {panel[0]} ({project})")
    print(
        f"\nAll 28 parallel jobs preserved {len(result['oracle']['ids']):,} target verdicts. The two live plans differed in {changed}/7 blocks."
    )
    print(
        "\nMedians in ms. Prepare includes publication. Plan and process sum all workers. Phase and residual use the longest worker. Spread compares the longest and shortest processes. Warm excludes profile read. Scratch includes calibration and read.\n"
    )
    print(
        "| Method | Prepare | Plan | Phase | Residual | Process | Spread | Warm | Read | Prior | Scratch |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|")
    warm, totals = {}, {}
    for m in METHODS:
        samples = []
        warm[m] = []
        totals[m] = []
        for i, row in enumerate(result["rows"]):
            record = row[m]
            t = record["job"]
            wall = t["wall_ns"]
            load = record["load_ns"]
            pair = prior["telemetry"][i]
            if m == "median":
                calibration = sum(j["wall_ns"] for j in prior["jobs"]) + (
                    result["write_ns"]
                    if project == "mixed"
                    else data["target"]["costs"]["all"][0]
                )
            elif m == "scout":
                calibration = 0
            else:
                calibration = pair["record"]["wall_ns"]
            stats = timing({"jobs": [t], "wall_ns": wall}, load, calibration)
            workers = [r["process_ns"] for r in t["runs"]]
            samples.append(
                (
                    *stats[:5],
                    max(workers) - min(workers),
                    wall,
                    load,
                    calibration,
                    stats[-1],
                )
            )
            warm[m].append(wall)
            totals[m].append(
                stats[-1] + (pair["plain"]["wall_ns"] if m == "scout" else 0)
            )
        print(
            f"| {m} | "
            + " | ".join(f"{median(column) / 1e6:.3f}" for column in zip(*samples))
            + " |"
        )
    print(
        "\nPaired savings for robust relative to each baseline. Two jobs include the required source run and target profile read.\n"
    )
    for label, values, controls in (
        ("warm", warm, METHODS[:-1]),
        ("two jobs", totals, ["scout", "single"]),
    ):
        for control in controls:
            wins, gain, lo, hi = compare(values[control], values["robust"])
            print(
                f"* {label} vs {control}, {wins}/7 wins, {gain:.2%} [{lo:.2%}, {hi:.2%}]"
            )
    wins, gain, *_ = compare(warm["median"], warm["robust"])
    paired = compare(totals["scout"], totals["robust"])[1]
    passed = wins >= 4 and gain >= 0.05 and paired >= -0.02
    stripes = [sum(flag for _, flag in plan) for plan in orders.values()]
    print(
        f"\nSingle striped {stripes[0]}/7 times and robust striped {stripes[1]}/7 times. Panel criterion {'met' if passed else 'missed'}."
    )


def archive(project):
    with gzip.open(HERE / f"live_{project}.json.gz", "rt") as f:
        return json.load(f)


if __name__ == "__main__":
    project = sys.argv[1]
    if len(sys.argv) == 2:
        result = archive(project)
    else:
        path = Path(sys.argv[2])
        if path.exists():
            result = json.loads(path.read_bytes())
        else:
            with TemporaryDirectory(dir=ROOT / "build") as temp:
                result = measure(Path(temp), project, path.parent)
            with path.open("xb") as f:
                f.write(encode(result))
    render(result, project)
