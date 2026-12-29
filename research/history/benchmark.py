"""D3 measured replay. Run only after preparing all pinned sources."""
import json
from pathlib import Path
import platform
from random import Random
from statistics import fmean, median, geometric_mean
from time import perf_counter_ns as clock

from separatrix.revisions.measure import measure
from .order import POLICIES, functions
from .prepare import CASES, HERE, WORK
from .replay import invoke, validate


def neighbor_scores(traces):
    """Charge response only to functions reached by the test being ranked."""
    symbols = {event: event[0] for trace in traces for event in trace}
    responses = [measure(symbols, x, y).distances for x, y in zip(traces, traces[1:])]
    scores = []
    for i, trace in enumerate(traces):
        neighbors = responses[max(i - 1, 0):i + 1]
        scores.append({f: fmean(row.get(f, 0.) for row in neighbors)
                       for f in sorted({event[0] for event in trace}) if neighbors})
    return scores


def profile(name, good):
    """Build separate baseline caches and charge each policy its required work."""
    directory = WORK / name
    for version in ("good", "bad"):
        source = directory / version / "src" / CASES[name]["module"]
        (directory / f"{version}.py").write_bytes(source.read_bytes())
    old, new = (functions((directory / f"{v}.py").read_text()) for v in ("good", "bad"))
    changed = sorted(f for f in old if new.get(f) != old[f])

    def cache(key, produce):
        start = clock()
        (directory / f"{key}.json").write_text(json.dumps(produce()))
        return clock() - start

    durations = good["elapsed_ns"] + cache("shortest", lambda: good["durations"])
    start = clock()
    traced = invoke(name, "good", mode="trace")
    traces = [[tuple(event) for event in trace] for trace in traced["traces"]]
    trace_ns = clock() - start
    if traced["ids"] != good["ids"] or len(traces) != len(good["ids"]) or not any(traces):
        raise ValueError(f"{name}: invalid profile")
    lines = trace_ns + cache("lines", lambda: [sorted({line for _, line in t}) for t in traces])
    reached = trace_ns + cache("reached", lambda: [sorted({f for f, _ in t}) for t in traces])
    sensitivity = reached + cache("sensitivity", lambda: neighbor_scores(traces))
    costs = dict(original=0, random=0, shortest=durations, total=lines, additional=lines,
                 changed=reached, sensitivity=sensitivity)
    return {"changed": changed, "trace_ns": trace_ns, "costs_ns": costs,
            "trace_events": sum(map(len, traces)),
            "touching": sum(any(f in changed for f, _ in t) for t in traces)}


def replay_case(name):
    """Interleave real, uninstrumented, stop-on-failure runs in seven blocks."""
    good, failures = validate(name)
    baseline = profile(name, good)
    ids = good["ids"]
    observations = []
    rng = Random(42)
    for block in range(7):
        policies = list(POLICIES)
        rng.shuffle(policies)
        for policy in policies:
            seed = rng.getrandbits(32)
            data = invoke(name, "bad", "time", policy, seed)
            order = data["order"]
            if data["ids"] != ids or sorted(order) != list(range(len(ids))):
                raise ValueError("Suite or order drift")
            first = next(i for i, index in enumerate(order) if ids[index] in failures)
            if data["failures"] != [ids[order[first]]] or len(data["durations"]) != first + 1:
                raise ValueError("Order-dependent failure")
            observations.append(dict(block=block, policy=policy, seed=seed, first=order[first],
                                     rank=first + 1, **{k: data[k] for k in ("wall_ns", "loop_ns", "order_ns")}))
        print(name, "block", block + 1, flush=True)
    return dict(tests=len(ids), failures=failures, profile=baseline, observations=observations)


def summarize(cases):
    """Apply the fixed warm-wall decision rule with one vote per repository."""
    by_case = {}
    for name, case in cases.items():
        by_case[name] = {}
        for p in POLICIES:
            trials = [o for o in case["observations"] if o["policy"] == p]
            if len(trials) != 7 or len({r["block"] for r in trials}) != 7:
                raise ValueError("Incomplete timing blocks")
            stats = {k: median(row[k] for row in trials) for k in ("wall_ns", "order_ns", "loop_ns", "rank")}
            stats["cold_ns"] = stats["wall_ns"] + case["profile"]["costs_ns"][p]
            by_case[name][p] = stats

    metrics = {}
    for policy in POLICIES:
        metrics[policy] = {}
        for metric in ("wall_ns", "cold_ns", "loop_ns"):
            ratios = [v["sensitivity"][metric] / v[policy][metric] for v in by_case.values()]
            metrics[policy][metric] = dict(geomean=geometric_mean(ratios), worst=max(ratios),
                                           wins=sum(x < 1 for x in ratios))
    controls = [metrics[p]["wall_ns"] for p in ("original", "changed")]
    advance = len(cases) >= 3 and all(x["wins"] > len(cases)/2 and x["geomean"] <= .9
                                     and x["worst"] <= 1.25 for x in controls)
    return dict(medians=by_case, ratios=metrics, advance=advance)


def main():
    """Publish only complete runs. Save per-case checkpoints under build/."""
    cases = {}
    for name in CASES:
        cases[name] = replay_case(name)
        (WORK / name / "complete.json").write_text(json.dumps(cases[name]))
    results = dict(platform=platform.system(), machine=platform.machine(), python=platform.python_version(),
                   cases=cases, summary=summarize(cases))
    (HERE / "results.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
