"""Vary the source observation on each target block."""

import gzip
import json
import sys
from functools import partial
from importlib.metadata import version
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from . import learn_report, stream
from .combined_report import replay_stream
from .forward_report import HERE, audit_job, check
from .learn import ROOT, STUDIES, encode, placement, summary
from .route import execute, local_plan, routed_trial

METHODS = ["scout", "fixed", "learned"]


def reference(data):
    return {k: data["target"][k] for k in ("ids", "outcomes")}


def profile(data, panel, i):
    job = data["source"]["telemetry"][i]["record"]["job"]
    return summary(data["source"]["ids"], panel, job)


def measure(base, project):
    panel, _, target, seed = STUDIES[project]
    packages = {p: version(p) for p in target}
    if packages != target:
        raise ValueError("Target drift")
    data = learn_report.archive(project)
    learn_report.verify(data, project)
    ref = reference(data)
    oracle = execute(base, panel)
    if any(oracle[k] != v for k, v in ref.items()):
        raise ValueError("Reference drift")
    path = base / "profile.json"
    rng = Random(seed + 200)
    rows = []
    for i in range(7):
        path.write_bytes(encode(profile(data, panel, i)))
        order = METHODS.copy()
        rng.shuffle(order)
        row = {}
        for m in order:
            if m == "scout":
                job = stream.trial(base, ref, m, panel)
                load = 0
            else:
                start = clock()
                compact = json.loads(path.read_bytes())
                load = clock() - start
                job = routed_trial(
                    base,
                    compact,
                    ref,
                    "static",
                    panel=panel,
                    router=partial(placement, method=m),
                )
            row[m] = {"job": job, "load_ns": load}
        rows.append(row)
        print(i, flush=True)
    return {"packages": packages, "oracle": oracle, "rows": rows}


def verify(result, project):
    panel, _, target, seed = STUDIES[project]
    data = learn_report.archive(project)
    learn_report.verify(data, project)
    ref = reference(data)
    ids = ref["ids"]
    if result["packages"] != target or any(
        result["oracle"][k] != v for k, v in ref.items()
    ):
        raise ValueError("Reference drift")
    check(result["oracle"], len(ids))
    features = data["target"]["rows"][0]["scout"]["features"]
    for i, row in enumerate(learn_report.blocks(result["rows"], seed + 200, METHODS)):
        compact = profile(data, panel, i)
        for m, record in row.items():
            t = record["job"]
            load = record["load_ns"]
            if type(load) is not int or load < 0 or (m == "scout") != (load == 0):
                raise ValueError("Profile load drift")
            if m == "scout":
                expected = replay_stream(ids, panel, m, features, t)
            else:
                routes = placement(compact, m)
                if t["routes"] != routes or not 0 < t["route_ns"] < t["publish_ns"]:
                    raise ValueError("Chain route drift")
                expected = local_plan(None, ids, "static", routes)
            audit_job(t, ids, expected, inline=True)
    return data["source"]["telemetry"]


def totals(rows, source, method):
    key = "plain" if method == "scout" else "record"
    prior = [r[key]["wall_ns"] for r in source]
    target = [r[method]["load_ns"] + r[method]["job"]["wall_ns"] for r in rows]
    return prior, target, [a + b for a, b in zip(prior, target)]


def screen(control, candidate):
    if len(control) != 7 or len(candidate) != 7:
        raise ValueError("Incomplete pairs")
    pairs = list(zip(control, candidate))
    savings = median((a - b) / a for a, b in pairs)
    return savings, sum(b < a for a, b in pairs) >= 4 and savings >= 0.05


def render(result, project):
    source = verify(result, project)
    rows = result["rows"]
    print(
        "# D"
        + str(100 + list(STUDIES).index(project))
        + " · "
        + {
            "index": "pandas indexes",
            "numerical": "SciPy numerical methods",
            "pooled": "pandas arithmetic and conversions",
            "graph": "NetworkX graph algorithms",
        }[project]
    )
    print(
        f"\nSeven source pairs and 21 new target jobs. All {len(result['oracle']['ids'])} target cases preserved their reference verdicts."
    )
    print(
        "\nMedians in ms. Target includes profile read. Total is the median of paired sums. Routes count distinct static file maps.\n"
    )
    print("| Method | Source | Read | Target | Total | Routes |")
    print("|:--|--:|--:|--:|--:|--:|")
    times = {}
    for m in METHODS:
        prior, target, total = totals(rows, source, m)
        times[m] = (target, total)
        load = [r[m]["load_ns"] for r in rows]
        maps = (
            len({json.dumps(r[m]["job"]["routes"], sort_keys=True) for r in rows})
            if m != "scout"
            else "live"
        )
        print(
            f"| {m} | {median(prior) / 1e6:.2f} | {median(load) / 1e6:.3f} | {median(target) / 1e6:.2f} | {median(total) / 1e6:.2f} | {maps} |"
        )
    print(
        "\nPaired ratios and wins for the second method. Savings are median differences.\n"
    )
    for a, b in [("scout", "learned"), ("scout", "fixed"), ("fixed", "learned")]:
        for label, left, right in zip(("target", "total"), times[a], times[b]):
            ratios = [x / y for x, y in zip(left, right)]
            gain = median(x - y for x, y in zip(left, right))
            print(
                f"* {a} / {b} {label} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(r > 1 for r in ratios)}/7 wins, {gain / 1e6:.2f} ms saved."
            )

    savings, passed = screen(times["scout"][1], times["learned"][1])
    change = "less" if savings >= 0 else "more"
    print(
        f"\nLearned took {abs(savings):.2%} {change} time at the paired median across two jobs relative to scout. Panel criterion {'met' if passed else 'missed'}."
    )


def archive(project):
    with gzip.open(HERE / f"chain_{project}.json.gz", "rt") as f:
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
                result = measure(Path(temp), project)
            path.write_bytes(encode(result))
    render(result, project)
