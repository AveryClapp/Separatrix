"""Offline D13 schedule, phase and equivalence checks."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
from statistics import median
import sys

from separatrix.scheduling import longest_first
from .holdout import HERE, METHODS, PROJECTS


def audit(rows):
    if [(row["project"], row["block"]) for row in rows] != list(product(PROJECTS, range(7))):
        raise ValueError("Missing project or block")
    rng = Random(2036)
    frozen = {}
    for row in rows:
        methods = list(METHODS)
        rng.shuffle(methods)
        name, sizes, digests = row["project"], row["sizes"], row["digests"]
        if list(row["runs"]) != methods or frozen.setdefault(name, (sizes,digests)) != (sizes,digests):
            raise ValueError("Execution order or evidence drift")
        if len(digests) != 4 or any(len(bytes.fromhex(x)) != 32 for x in digests):
            raise ValueError("Missing evidence")
        empty = sha256(b"").hexdigest()
        if digests[0] == empty or (name == "png" and digests[-1] == empty) or (name == "yaml" and digests[1] == empty):
            raise ValueError("Empty output")
        prior = {p: v for p, (_, v) in row["calibration"]["actions"].items() if p.endswith(".o")}
        if not prior or not sizes:
            raise ValueError("Missing task weights")
        for method, t in [("prior", row["calibration"]), *row["runs"].items()]:
            if t["wall"] != t["build"]+t["test"] or min(t["test"], t["build"]) <= 0:
                raise ValueError("Incorrect stage totals")
            actions = t["actions"]
            if set(actions) != set(prior if method=="prior" else sizes) | {"program"}:
                raise ValueError("Wrong task inventory")
            if method in ("lexical", "longest", "size"):
                expected = sorted(sizes) if method == "lexical" else longest_first(
                    sizes, prior if method == "longest" else sizes)
                if list(actions) != expected + ["program"]:
                    raise ValueError("Wrong submission order")
            if any(start < 0 or duration < 0 or start+duration > t["build"]
                   for start,duration in actions.values()):
                raise ValueError("Invalid action clock")


def render(rows):
    audit(rows)
    print("# D13 · unseen native projects")
    print("\nRatios above 1 favor the right-hand method. Ranges span seven paired blocks.")
    print("\n| Project | Comparison | Median | Range | Wins |")
    print("|:--|:--|--:|--:|--:|")
    decisions = {}
    for project in PROJECTS:
        group = [r for r in rows if r["project"] == project]
        for left, right in (("informed","longest"), ("ninja","size"), ("size","longest"),
                            ("lexical","size"), ("lexical","longest"), ("ninja","charged longest")):
            ratios = [r["runs"][left]["wall"] / (r["runs"][right.split()[-1]]["wall"] +
                      (r["calibration"]["wall"] if right.startswith("charged") else 0)) for r in group]
            wins = sum(x > 1 for x in ratios)
            decisions.setdefault((left,right), []).append(median(ratios)>1 and wins>3)
            print(f"| {project} | {left} / {right} | {median(ratios):.3f} | "
                  f"{min(ratios):.3f}–{max(ratios):.3f} | {wins}/7 |")
    for key in (("informed","longest"), ("ninja","size")):
        print(f"\n{key[1]} meets the registered transfer rule on both projects: {all(decisions[key])}")
    print("\n## Wall times in milliseconds")
    print("\n| Project | Block | Calibration | Fresh Ninja | Informed Ninja | Lexical | Size | Longest |")
    print("|:--|--:|--:|--:|--:|--:|--:|--:|")
    for r in rows:
        times = [r["calibration"]["wall"], *[r["runs"][k]["wall"] for k in METHODS]]
        print(f"| {r['project']} | {r['block']+1} |", " | ".join(f"{t/1e6:.2f}" for t in times),"|")


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"holdout-results.json"
    render(json.loads(path.read_text()))
