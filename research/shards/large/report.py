"""Check D22 assignments against raw serial timings and render paired results."""

import gzip
import json
import sys
from pathlib import Path
from random import Random
from statistics import median

from .run import FILES, plan

HERE = Path(__file__).parent


def check(run, n):
    if len(run["us"]) != n or min(run["us"]) < 0 or run["process_ns"] <= 0:
        raise ValueError("Invalid timing vector")


def audit(data):
    if list(data["projects"]) != list(FILES) or data["packages"] != {
        "numpy": "2.2.5",
        "scipy": "1.15.2",
    }:
        raise ValueError("Project drift")
    rng = Random(2047)
    for project, d in data["projects"].items():
        ids = d["ids"]
        n = len(ids)
        if (
            len(set(ids)) != n
            or len(d["outcomes"]) != n
            or len(d["samples"]) != 3
            or len(d["rows"]) != 7
        ):
            raise ValueError("Incomplete panel")
        for file in FILES[project]:
            if not any(node.startswith(file + "::") for node in ids):
                raise ValueError("Missing file")
        for phases in d["outcomes"]:
            if [p[0] for p in phases] not in (
                ["setup", "call", "teardown"],
                ["setup", "teardown"],
            ) or any(p[1] not in ("passed", "skipped") for p in phases):
                raise ValueError("Unexpected outcome")
        for s in d["samples"]:
            check(s, n)
        if d["calibration_ns"] < sum(s["process_ns"] for s in d["samples"]):
            raise ValueError("Calibration drift")
        methods = ["hybrid", "scenario"]
        plans = {m: plan(d["samples"], m) for m in methods}
        for row in d["rows"]:
            order = methods.copy()
            rng.shuffle(order)
            if list(row) != order:
                raise ValueError("Block drift")
            for m, t in row.items():
                if t["shards"] != plans[m] or sorted(
                    i for s in t["shards"] for i in s
                ) != list(range(n)):
                    raise ValueError("Assignment drift")
                if t["plan_ns"] <= 0 or len(t["runs"]) != 3:
                    raise ValueError("Missing worker")
                for shard, r in zip(t["shards"], t["runs"]):
                    check(r, len(shard))
                    if t["wall_ns"] < t["plan_ns"] + r["process_ns"]:
                        raise ValueError("Missing costs")


def stages(t):
    slow = max(t["runs"], key=lambda r: r["process_ns"])
    items = 1000 * sum(slow["us"])
    return [
        t["plan_ns"],
        items,
        slow["process_ns"] - items,
        slow["process_ns"],
        t["wall_ns"],
    ]


def archived():
    with gzip.open(HERE / "results.json.gz", "rt") as f:
        return json.load(f)


def render(data):
    audit(data)
    print("# D22 · timing scenarios versus individual hybrid")
    print(
        f"\n{data['system']} {data['machine']}, Python {data['python']}. Times are medians in milliseconds."
    )
    print(
        "\nItem and residual times refer to the longest process. Residual includes imports, collection, dispatch and shutdown."
    )
    for project, d in data["projects"].items():
        cold = d["calibration_ns"]
        skipped = sum(
            any(p[1] == "skipped" for p in phases) for phases in d["outcomes"]
        )
        print(f"\n## {project} {data['packages'][project]}")
        print(
            f"\n{len(d['ids'])} collected, {skipped} skipped or expected failures. Three serial profiles cost {cold / 1e6:.1f} ms."
        )
        print(
            "\n| Policy | Planning | Items | Residual | Longest process | Wall | Cold wall |"
        )
        print("|:--|--:|--:|--:|--:|--:|--:|")
        for m in ("hybrid", "scenario"):
            runs = [row[m] for row in d["rows"]]
            metrics = [stages(t) + [cold + t["wall_ns"]] for t in runs]
            print(
                "|",
                m,
                "|",
                " | ".join(f"{median(c) / 1e6:.2f}" for c in zip(*metrics)),
                "|",
            )
        ratios = [r["hybrid"]["wall_ns"] / r["scenario"]["wall_ns"] for r in d["rows"]]
        print(
            f"\nMedian paired hybrid / scenario {median(ratios):.3f}× [{min(ratios):.3f}, {max(ratios):.3f}]. Scenario won {sum(x > 1 for x in ratios)}/7 pairs."
        )


if __name__ == "__main__":
    render(
        json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else archived()
    )
