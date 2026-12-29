"""Recompute D19 and D20 segments, critical item and worker assignments from measurements."""

import json
import sys
from collections import Counter
from pathlib import Path
from random import Random
from statistics import median

from separatrix.sharding import schedule

from .granularity import policies, segment
from .report import HERE, SUITES


def render(data, control=False):
    samples = data["samples"]
    if list(samples) != list(SUITES) or len(data["rows"]) != 7:
        raise ValueError("Incomplete panel")
    costs, setup = {}, {}
    for name, runs in samples.items():
        if len(runs) != 3 or len({r["calls"] for r in runs}) != 1:
            raise ValueError("Invalid profile")
        for r in runs:
            if (
                r["calls"] != len(r["items_us"])
                or sum(r["items_us"]) != sum(r["costs_us"])
                or r["failures"]
            ):
                raise ValueError("Invalid item coverage")
        setup[name] = median(
            round(r["wall_ns"] / 1000) - sum(r["costs_us"]) for r in runs
        )
        costs[name] = [median(v) for v in zip(*(r["items_us"] for r in runs))]
    bound, suite, index = max(
        (c + setup[n], n, i) for n, times in costs.items() for i, c in enumerate(times)
    )
    n, i, test, published = data["critical"]
    if (published, n, i) != (bound, suite, index) or data["setup"] != setup:
        raise ValueError("Critical item mismatch")
    rng = Random(2045 if control else 2044)
    result = {m: [] for m in policies(control)}
    for row in data["rows"]:
        order = list(result)
        rng.shuffle(order)
        if list(row) != order:
            raise ValueError("Invalid block")
        for method, t in row.items():
            ends, spec = segment(costs, setup, method)
            if t["ends"] != ends or t["plan"] != schedule(
                **spec, policy=policies(control)[method]
            ):
                raise ValueError("Segmentation or plan drift")
            if (
                t["total_ns"] != t["wall_ns"] + t["segment_ns"]
                or len(t["workers"]) != 3
            ):
                raise ValueError("Timing or worker drift")
            found, critical = Counter(), []
            for w, shard in zip(t["workers"], t["plan"]["shards"]):
                actual = []
                for r in w["runs"]:
                    name = r["name"]
                    cuts = [0] + ends[name]
                    actual.extend((name, j) for j in r["chunks"])
                    if (
                        r["calls"] != sum(cuts[j + 1] - cuts[j] for j in r["chunks"])
                        or r["failures"]
                    ):
                        raise ValueError("Invalid verdict")
                    found[name] += r["calls"]
                    owns = name == suite and any(
                        cuts[j] <= index < cuts[j + 1] for j in r["chunks"]
                    )
                    if owns != ("critical_us" in r):
                        raise ValueError("Critical item misplaced")
                    if owns:
                        critical.append(r["critical_us"])
                tasks = [(k, j) for k, v in ends.items() for j in range(len(v))]
                if actual != [tasks[j] for j in shard]:
                    raise ValueError("Worker assignment drift")
            if found != {n: len(v) for n, v in costs.items()} or len(critical) != 1:
                raise ValueError("Missing calls")
            result[method].append(
                [
                    t["plan"]["makespan"] / 1000,
                    critical[0] / 1000,
                    (t["plan_ns"] + t["segment_ns"]) / 1e6,
                    t["total_ns"] / 1e6,
                ]
            )
    calibration = sum(r["wall_ns"] for runs in samples.values() for r in runs) / 1e6
    print(
        "# D20 · does exact placement help?"
        if control
        else "# D19 · can the bottleneck be split?"
    )
    print(
        f"\nSeparate serial calibration cost {calibration:.1f} ms across 15 processes."
    )
    print(
        f"\nLongest calibrated item with its suite setup costs {bound / 1000:.2f} ms "
        f"({costs[suite][index] / 1000:.2f} ms plus {setup[suite] / 1000:.2f} ms)."
    )
    print(f"\nCritical item `{test}`.")
    print("\n| Method | Predicted ms | Critical item ms | Planning ms | Wall ms |")
    print("|:--|--:|--:|--:|--:|")
    for m, records in result.items():
        print("|", m, "|", " | ".join(f"{median(x):.3f}" for x in zip(*records)), "|")
    for m, records in result.items():
        if m == "balanced":
            continue
        ratios = [a[-1] / b[-1] for a, b in zip(records, result["balanced"])]
        print(
            f"\nMedian paired {m} / balanced {median(ratios):.3f}× "
            f"[{min(ratios):.3f}, {max(ratios):.3f}]. Balanced won {sum(v > 1 for v in ratios)}/7 blocks."
        )


if __name__ == "__main__":
    control = "--control" in sys.argv
    args = [v for v in sys.argv[1:] if v != "--control"]
    path = (
        Path(args[0])
        if args
        else HERE / ("control.json" if control else "segments.json")
    )
    render(json.loads(path.read_text()), control)
