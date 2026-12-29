"""Validate measurements without executing external commands."""
import json
from pathlib import Path
from random import Random
from statistics import median
import sys

from .model import analyze
from .run import HERE, NAMES


def evaluate(file=HERE / "results.json"):
    traces = json.loads((HERE / "traces.json").read_text())
    data = json.loads(file.read_text())["data"]
    if list(data) != list(traces):
        raise ValueError("Missing or reordered trace")
    rng = Random(2029)
    report = {}
    for project, rows in data.items():
        masks = traces[project]["masks"]
        steps = [(-1, 0)] + [(i, m) for i, m in enumerate(masks) if i >= 100 and m][:12] + [(-2, 0)]
        if len(steps) != 14 or len(masks) != 200 or len(rows) != 42:
            raise ValueError("Wrong number of steps")
        for pos, row in enumerate(rows):
            methods = ["full", "reuse"]
            rng.shuffle(methods)
            if (list(row["runs"]) != methods or row["block"] != pos//14 or
                    (row["index"], row["mask"]) != steps[pos%14]):
                raise ValueError("Incorrect schedule")
            if row["digests"] != rows[pos%14]["digests"] or list(row["digests"]) != list(NAMES):
                raise ValueError("Drifting outputs")
            changed = [name for i, name in enumerate(NAMES)
                       if row["index"] == -1 or row["mask"] & (1 << i)]
            if pos % 14 and [n for n in NAMES if row["digests"][n] != rows[pos-1]["digests"][n]] != changed:
                raise ValueError("Unexpected output change")
            for method, run in row["runs"].items():
                if list(run["executed"]) != (list(NAMES) if method == "full" else changed):
                    raise ValueError("Unexpected hit or miss")
                if min([run["wall"], *run["executed"].values()]) <= 0 or sum(run["executed"].values()) > run["wall"]:
                    raise ValueError("Inconsistent timings")
        result = analyze(masks, rows)
        for label, indices in (("sequence", range(14)), ("repeat", [13]), ("edits", range(1, 13))):
            times = {m: [sum(rows[14*b+i]["runs"][m]["wall"] for i in indices)
                         for b in range(3)] for m in methods}
            ratios = [x/y for x, y in zip(times["full"], times["reuse"])]
            result[label] = dict(median=median(ratios), minimum=min(ratios), maximum=max(ratios))
        report[project] = result
    return report


if __name__ == "__main__":
    data = evaluate(Path(sys.argv[1])) if len(sys.argv)>1 else evaluate()
    print("| Edit trace | Sequence (range) | Edits alone | Repeat | Sum of marginal bits | Joint bits |")
    print("|:---|---:|---:|---:|---:|---:|")
    for name, r in data.items():
        s = r["sequence"]
        print(f"| {name} | {s['median']:.2f} ({s['minimum']:.2f}–{s['maximum']:.2f}) | "
              f"{r['edits']['median']:.2f} | {r['repeat']['median']:.2f} | {r['marginal']:.2f} | {r['joint']:.2f} |")
    print("\n| Trace | Fee ms | Whole | Singletons | Independence | Joint | Oracle ms | Layout bits |")
    print("|:---|---:|---:|---:|---:|---:|---:|---:|")
    for name, r in data.items():
        for fee, record in r["fees"].items():
            ratios = record["ratios"]
            print(f"| {name} | {fee} | {ratios['whole']:.3f} | {ratios['single']:.3f} | "
                  f"{ratios['independent']:.3f} | {ratios['joint']:.3f} | {record['oracle_ms']:.2f} | "
                  f"{record['thermal']['bits']:.2f} |")
    passed = all(r["sequence"]["median"] >= 1000 for r in data.values())
    print("\n1,000× on all sequences", "PASS" if passed else "MISS")
