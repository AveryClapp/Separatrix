"""Audit D68–69 paired branches with the exact split and pooled plans."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from statistics import median

from . import cold_stripe, pilot, registry, scout, slope, stream, stripe
from .combined import METHODS, fixed, histories, policy, references, study
from .forward_report import HERE, audit_job, check
from .replica_report import local_plan, lpt, planner
from .reserve import replay_partial
from .residual import route
from .residual_report import replay
from .series import size_route


def archive(project):
    with gzip.open(HERE / f"combined_{project}.json.gz", "rt") as stream:
        return json.load(stream)


def verify(data, project):
    target, seed, panels, report, names, methods = study(project)
    pairs, sources = histories(project)
    for p, name in zip(pairs, names):
        report.verify(p, name)
    refs = references(pairs, project)
    if project == "registry":
        files = registry.subset(panels[2], route(sources[2], "lpt_one"))
        diagnostic = data["diagnostic"]
        if diagnostic["wall_ns"] <= 0:
            raise ValueError("Invalid collection time")
        registry.check_missing(refs[2]["ids"], files, diagnostic["ids"])
    if (
        data["packages"] != target
        or data["load_ns"] <= 0
        or len(data["rows"]) != 7
        or len(data["oracles"]) != 3
    ):
        raise ValueError("Invalid study")
    for ref, run in zip(refs, data["oracles"]):
        if any(run[k] != ref[k] for k in ref):
            raise ValueError("Serial reference drift")
        check(run, len(ref["ids"]))
    if project in ("cold_stripe", "transfer", "stream", "giant"):
        features = {
            f: v
            for p in pairs
            for f, v in p["target"]["rows"][0]["blend"]["features"].items()
        }
    if project in ("flow", *pilot.STUDIES, *scout.STUDIES):
        features = {
            f: [size]
            for p in pairs
            for f, size in p["target"]["rows"][0]["bytes"]["sizes"].items()
        }
    rng = Random(seed)
    for row in data["rows"]:
        order = methods.copy()
        rng.shuffle(order)
        if list(row) != order:
            raise ValueError("Block drift")
        for m, record in row.items():
            method, search = policy(m)
            parts = (0, 1) if m.startswith("split_") else (2,)
            jobs = record["jobs"]
            if len(jobs) != len(parts) or record["wall_ns"] < sum(
                t["wall_ns"] for t in jobs
            ):
                raise ValueError("Uncharged job")
            for j, t in zip(parts, jobs):
                source = sources[j]
                ids = refs[j]["ids"]
                if method in stream.POLICIES:
                    values = (
                        {f: v[:1] for f, v in features.items()}
                        if method in (*stream.BYTE_POLICIES, *pilot.RATES, *scout.RATES)
                        else features
                    )
                    if (
                        t["features"] != values
                        or not 0 < t["route_ns"] < t["publish_ns"]
                    ):
                        raise ValueError("Stream feature or planning drift")
                    files = stream.order(panels[2], values, method)
                    expected = stream.replay(
                        ids,
                        files,
                        method in stream.STRIPED,
                        t["trace"],
                        t["runs"],
                        probe=(scout.RATES[method], sum(v[0] for v in values.values()))
                        if method in scout.RATES
                        else None,
                        rule=(pilot.RATES[method], sum(v[0] for v in values.values()))
                        if method in pilot.RATES
                        else None,
                    )
                elif method in ("cyclic", "median"):
                    expected = planner(source, ids, method)
                else:
                    if method == "bytes":
                        if t["sizes"] != {f: v[0] for f, v in features.items()}:
                            raise ValueError("Byte size drift")
                        routes = size_route(t["sizes"], panels[2])
                    elif method in cold_stripe.COLD:
                        if t["features"] != features:
                            raise ValueError("Cold feature drift")
                        routes = cold_stripe.route(features, method, panels[2])
                    elif method in stripe.WIDTHS:
                        routes = stripe.placement(
                            source, [p["source"]["jobs"][0] for p in pairs], method
                        )
                    elif method == "fixed":
                        routes = fixed(sources)
                    elif method == "bound":
                        routes = registry.bound(source)
                    elif method in slope.POLICIES:
                        routes = slope.placement(
                            source, [p["source"]["jobs"][0] for p in pairs], method
                        )
                    elif method == "lpt":
                        routes = lpt(source)
                    else:
                        routes = route(source, method, search=search)
                    if routes != t["routes"] or not 0 < t["route_ns"] < t["publish_ns"]:
                        raise ValueError("Route drift")
                    if method in ("single", "slack"):
                        expected = replay_partial(None, ids, t, routes)
                    elif method not in (*stripe.WIDTHS, *cold_stripe.STATIC) and any(
                        len(w) > 1 for w in routes.values()
                    ):
                        expected = replay(source, ids, t, routes=routes)
                    else:
                        if "trace" in t:
                            raise ValueError("Unexpected queue")
                        expected = local_plan(source, ids, "static", routes)
                audit_job(t, ids, expected, inline=True)
        if project == "delta":
            if (
                row["original"]["jobs"][0]["routes"]
                != row["delta"]["jobs"][0]["routes"]
            ):
                raise ValueError("Placement drift")
            continue
        if "split_lpt_one" not in row:
            continue
        left, right = row["split_lpt_one"]["jobs"]
        if row["fixed"]["jobs"][0]["routes"] != {**left["routes"], **right["routes"]}:
            raise ValueError("Ownership drift")
    return pairs, refs


def timing(record, load, calibration):
    jobs = record["jobs"]
    slow = [max(j["runs"], key=lambda r: r["process_ns"]) for j in jobs]
    phases = sum(sum(r["us"]) for r in slow) * 1000
    residual = sum(r["process_ns"] - r["plan_ns"] for r in slow) - phases
    wall = record["wall_ns"]
    return (
        sum(t["publish_ns"] for t in jobs),
        sum(r["plan_ns"] for t in jobs for r in t["runs"]),
        phases,
        residual,
        sum(r["process_ns"] for t in jobs for r in t["runs"]),
        wall,
        wall + load,
        wall + load + calibration,
    )


def render(data, project):
    pairs, refs = verify(data, project)
    rows = data["rows"]
    first = sum(p["source"]["jobs"][0]["wall_ns"] for p in pairs)
    full = sum(j["wall_ns"] for p in pairs for j in p["source"]["jobs"])
    methods = study(project)[-1]
    print(
        {
            "scipy": "# D68 · SciPy process reuse",
            "pandas": "# D69 · pandas process reuse",
            "slope": "# D72 · worker overhead on arrays and windows",
            "large": "# D73R · worker overhead on extensions and containers",
            "registry": "# D75 · pandas registration affinity",
            "transfer": "# D78 · pandas conversions and windows",
            "cold_stripe": "# D77 · cold stripes on pandas arithmetic and time",
            "scout_stress": "# D89 · concurrent counts on arithmetic and conversions",
            "scout_scipy": "# D90 · concurrent counts on SciPy signal and matrices",
            "scout_array": "# D91 · concurrent counts on arrays and arithmetic",
            "pilot_giant": "# D84 · online replication on arithmetic and time",
            "pilot_window": "# D85 · online replication on conversions and windows",
            "pilot_stress": "# D88 · threshold disagreement on arithmetic and conversions",
            "pilot_scipy": "# D87 · online replication on SciPy signal and matrices",
            "pilot_array": "# D86 · online replication on arrays and conversions",
            "flow": "# D81 · file dispatch on SciPy signal and matrices",
            "stream": "# D79 · file dispatch on conversions and windows",
            "giant": "# D80 · file dispatch on arithmetic and time",
            "stripe": "# D76 · pandas arithmetic and time",
            "delta": "# D71 · pandas incremental planning replay",
        }[project]
    )
    print(
        f"\n{len(refs[-1]['ids'])} items per comparison. All {len(methods) * len(rows)} timed comparisons preserved both suites. Loading took {data['load_ns'] / 1e6:.2f} ms. One prior job per suite cost {first / 1e6:.2f} ms and three each cost {full / 1e6:.2f} ms."
    )
    print(
        "\nMedians in ms. Phase and residual sum the longest worker of each invocation. Process and plan sum all workers. Preparation includes routing.\n"
    )
    print(
        "| Method | Prepare | Plan | Phase | Residual | Process | Warm | First use | Scratch |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|--:|--:|")
    for m in methods:
        method = m.removeprefix("split_")
        cost = (
            0
            if method in ("cyclic", "bytes", *cold_stripe.COLD, *stream.POLICIES)
            else full
            if method in ("median", "lpt")
            else first
        )
        values = [timing(row[m], data["load_ns"] if cost else 0, cost) for row in rows]
        print(
            f"| {m} | "
            + " | ".join(f"{median(col) / 1e6:.2f}" for col in zip(*values))
            + " |"
        )
    print("\nPaired warm ratios and wins for the second method.\n")
    comparisons = [
        ("split_lpt_one", "fixed"),
        ("split_lpt_one", "lpt_one"),
        ("split_cyclic", "cyclic"),
        ("split_median", "median"),
        ("fixed", "lpt_one"),
        *((m, "refine") for m in METHODS[3:-1]),
    ]
    if project == "delta":
        comparisons = [("original", "delta"), ("lpt_one", "delta")]
    if project in ("slope", "large"):
        comparisons = [(m, "robust") for m in methods[:-1]]
    if project == "registry":
        comparisons = [(m, "bound") for m in methods[:-1]]
    if project == "stripe":
        comparisons = [(m, "adaptive") for m in methods[:-1]]
    if project == "cold_stripe":
        comparisons = [(m, "minimax_stripes") for m in methods[:-1]] + [
            (m, "static_" + m) for m in ("single", "slack")
        ]
    if project == "transfer":
        comparisons = [(m, "static_single") for m in methods if m != "static_single"]
        comparisons += [(m, "adaptive") for m in ("median", "lpt_one")]
    if project in ("stream", "giant"):
        comparisons = [(m, "stream_top") for m in methods[:-1]]
        comparisons += [
            (m, "stream") for m in ("median", "lpt_one", "slack", "stream_bytes")
        ]
    if project == "flow":
        comparisons = [(m, "stream_bytes") for m in methods if m != "stream_bytes"]
    if project in pilot.STUDIES:
        comparisons = [(m, "pilot") for m in methods[:-1]]
        if project == "pilot_stress":
            comparisons += [(m, "eager") for m in ("median", "adaptive", "pilot")]
    if project in scout.STUDIES:
        comparisons = [(m, "scout") for m in methods[:-1]]
    for a, b in comparisons:
        ratios = [r[a]["wall_ns"] / r[b]["wall_ns"] for r in rows]
        print(
            f"* {a} / {b} {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}], {sum(x > 1 for x in ratios)}/7 wins."
        )

    if project == "registry":
        diagnostic = data["diagnostic"]
        print(
            f"\nCollection alone on the unprimed consumer worker took {diagnostic['wall_ns'] / 1e6:.2f} ms. Its {len(diagnostic['ids'])} items omitted only `{registry.EXTRA}`. This diagnostic is separate from timed jobs."
        )
    if project in pilot.STUDIES:
        print(
            "\nMedian maximum helper wait includes reading the count and is charged in plan.\n"
        )
        print("| Method | Pilot items | Total bytes | Replicate | Wait (ms) |")
        print("|:--|--:|--:|:--|--:|")
        for m in ("eager", "pilot"):
            jobs = [r[m]["jobs"][0] for r in rows]
            size = sum(v[0] for v in jobs[0]["features"].values())
            count = jobs[0]["runs"][0]["pilot_count"]
            decision = pilot.split(count, (pilot.RATES[m], size))
            wait = median(max(run["wait_ns"] for run in job["runs"]) for job in jobs)
            print(f"| {m} | {count} | {size} | {decision} | {wait / 1e6:.2f} |")
    if project in scout.STUDIES:
        print(
            "\nInitial files in byte order. Poll time is the median maximum per worker, including any final wait. Early claims count ordinary files taken before seeing all counts, summed per job then median.\n"
        )
        print("| File | Items |")
        print("|:--|--:|")
        job = rows[0]["scout"]["jobs"][0]
        files = stream.order(study(project)[2][2], job["features"], "scout")
        counts = job["runs"][0]["counts"]
        size = sum(v[0] for v in job["features"].values())
        for f, n in zip(files, counts):
            print(f"| `{f}` | {n} |")
        print(f"\nTotal file size {size} bytes.\n")
        print("| Method | Replicated ranks | Poll (ms) | Early claims |")
        print("|:--|:--|--:|--:|")
        for m in ("pilot", *scout.RATES):
            jobs = [r[m]["jobs"][0] for r in rows]
            wait = median(max(run["wait_ns"] for run in j["runs"]) for j in jobs)
            if m == "pilot":
                ranks = (
                    "1" if pilot.split(counts[0], (pilot.RATES[m], size)) else "none"
                )
                early = 0
            else:
                ranks = (
                    ", ".join(
                        str(i + 1)
                        for i, n in enumerate(counts)
                        if scout.split(n, (scout.RATES[m], size))
                    )
                    or "none"
                )
                early = median(
                    sum(run["transition"] for run in j["runs"]) for j in jobs
                )
            print(f"| {m} | {ranks} | {wait / 1e6:.2f} | {early} |")
    if project in ("stream", "giant", "flow", *pilot.STUDIES, *scout.STUDIES):
        print(
            "\nCollection times sum all file collections on the longest-running worker, included in residual.\n"
        )
        print("| Method | File collections | Collection (ms) |")
        print("|:--|--:|--:|")
        for m in methods:
            if m not in stream.POLICIES:
                continue
            workers = [r[m]["jobs"][0]["runs"] for r in rows]
            totals = [
                sum(max(group, key=lambda t: t["process_ns"])["collect_ns"])
                for group in workers
            ]
            count = sum(len(w["collect_ns"]) for w in workers[0])
            print(f"| {m} | {count} | {median(totals) / 1e6:.2f} |")
    if project in (
        "stripe",
        "cold_stripe",
        "transfer",
        "stream",
        "giant",
        "flow",
        *pilot.STUDIES,
        *scout.STUDIES,
    ):
        rate = slope.estimate([p["source"]["jobs"][0] for p in pairs])
        print(
            f"\nFitted overhead was {rate} µs per item. Counts include replicas. Spread is median longest minus shortest process time.\n"
        )
        print("| Method | Maximum copies per file | Items collected | Spread (ms) |")
        print("|:--|--:|--:|--:|")
        ids = refs[-1]["ids"]
        for m in methods:
            jobs = [r[m]["jobs"][0] for r in rows]
            routes = jobs[0].get("routes")
            copies = (
                [len(routes[n.split("::", 1)[0]]) for n in ids]
                if routes
                else [3] * len(ids)
            )
            if m in stream.POLICIES:
                files = stream.order(study(project)[2][2], jobs[0]["features"], m)
                shared = m in stream.STRIPED
                if m in pilot.RATES:
                    size = sum(v[0] for v in jobs[0]["features"].values())
                    shared = pilot.split(
                        jobs[0]["runs"][0]["pilot_count"], (pilot.RATES[m], size)
                    )
                replicated = {files[0]} if shared else set()
                if m in scout.RATES:
                    size = sum(v[0] for v in jobs[0]["features"].values())
                    replicated = {
                        f
                        for f, n in zip(files, jobs[0]["runs"][0]["counts"])
                        if scout.split(n, (scout.RATES[m], size))
                    }
                copies = [3 if n.split("::", 1)[0] in replicated else 1 for n in ids]
            spreads = []
            for t in jobs:
                times = [r["process_ns"] for r in t["runs"]]
                spreads.append(max(times) - min(times))
            print(
                f"| {m} | {max(copies)} | {sum(copies)} | {median(spreads) / 1e6:.2f} |"
            )
    if project in ("slope", "large"):
        rate = slope.estimate([p["source"]["jobs"][0] for p in pairs])
        print(
            f"\nFitted overhead was {rate} µs per item. Changed files compare worker sets with lpt_one. Spread is median longest minus shortest process time.\n"
        )
        print("| Method | Changed files | Spread (ms) |")
        print("|:--|--:|--:|")
        initial = rows[0]["lpt_one"]["jobs"][0]["routes"]
        for m in methods[2:]:
            jobs = [r[m]["jobs"][0] for r in rows]
            changes = sum(w != initial[f] for f, w in jobs[0]["routes"].items())
            spreads = []
            for t in jobs:
                times = [r["process_ns"] for r in t["runs"]]
                spreads.append(max(times) - min(times))
            print(f"| {m} | {changes} | {median(spreads) / 1e6:.2f} |")


if __name__ == "__main__":
    project = sys.argv[1]
    render(
        json.loads(Path(sys.argv[2]).read_text())
        if len(sys.argv) > 2
        else archive(project),
        project,
    )
