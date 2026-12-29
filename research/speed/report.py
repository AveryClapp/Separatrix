"""Audit the D4 design, summarize paired ratios and optionally enforce the target."""
import argparse
import json
from itertools import product
from pathlib import Path
from random import Random
from statistics import median

from .goal import METHODS, NAMES, STEPS, versions

TARGET = 1000
DATA = Path(__file__).with_name("results.json")


def audit(rows, snapshots=False):
    rng = Random(2028 if snapshots else 2027)
    if [(r["block"], r["step"]) for r in rows] != list(product(range(5), STEPS)):
        raise ValueError("Incomplete sequence")
    for row in rows:
        step = row["step"]
        methods = ["full", "parts"] if snapshots else list(METHODS)
        rng.shuffle(methods)
        if list(row["runs"]) != methods:
            raise ValueError("Wrong method order")
        if row["failed"] != [n for n, v in versions(step).items() if v == "bad"]:
            raise ValueError("Wrong verdict")
        for method, run in row["runs"].items():
            expected = list(NAMES)
            if method != "full" and step in ("repeat", "repeat_fix"):
                expected = []
            if method == "parts" and step in ("break_one", "repeat_failure", "fix_one"):
                expected = ["click"]
            if method == "parts" and step == "fix_all":
                expected.remove("click")
            if list(run["executed"]) != expected:
                raise ValueError(f"Unexpected cache behavior in {step}/{method}")
            costs = [run["scan"], *run["executed"].values()]
            if any(type(v) is not int or v <= 0 for v in [run["wall"], *costs]) or sum(costs) > run["wall"]:
                raise ValueError("Inconsistent clock data")


def summarize(rows, snapshots=False):
    audit(rows, snapshots)
    methods = ("full", "parts") if snapshots else METHODS
    results = {}
    for step in (*STEPS, "sequence"):
        times = {m: [sum(r["runs"][m]["wall"] for r in rows if r["block"] == b
                         and step in ("sequence", r["step"])) for b in range(5)] for m in methods}
        def ratios(a, b):
            return [x / y for x, y in zip(times[a], times[b])]
        speed = ratios("full", "parts")
        # All 5^5 resamples. Use inverse-ECDF percentiles, preserving block pairs.
        dist = sorted(median(s) for s in product(speed, repeat=5))
        results[step] = dict(ms=[median(times[m]) / 1e6 for m in methods],
                             whole=None if snapshots else median(ratios("full", "whole")),
                             relative=None if snapshots else median(ratios("whole", "parts")),
                             speed=median(speed), low=dist[78], high=dist[3046])
    return results


def table(rows, snapshots=False):
    results = summarize(rows, snapshots)
    if snapshots:
        print("| Transition | Full ms | Parts ms | Full/parts | 95% block spread |")
        print("|:--|--:|--:|--:|--:|")
    else:
        print("| Transition | Full ms | Whole ms | Parts ms | Full/whole | Whole/parts | Full/parts | 95% block spread |")
        print("|:--|--:|--:|--:|--:|--:|--:|--:|")
    for name, r in results.items():
        values = [*r["ms"], r["whole"], r["relative"], r["speed"]]
        print("|", name, "|", " | ".join(f"{v:.3f}" for v in values if v is not None),
              f"| {r['low']:.3f}–{r['high']:.3f} |")
    return all(results[s]["speed"] >= TARGET for s in STEPS)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path, default=DATA)
    parser.add_argument("--gate", action="store_true")
    args = parser.parse_args()
    data = json.loads(args.file.read_text())
    passed = table(data["rows"], data.get("contract") == "snapshots")
    print("\n1,000× across every transition", "PASS" if passed else "MISS")
    if args.gate and not passed:
        raise SystemExit(2)
