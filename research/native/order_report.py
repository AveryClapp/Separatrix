"""Offline verification of D11 schedules and archived output equivalence."""
import json
from itertools import product
from pathlib import Path
from random import Random
from statistics import median
import sys

from .order import METHODS, train
from .run import HERE, PROJECTS


def audit(rows):
    rng = Random(2034)
    old = json.loads((HERE/"results.json").read_text())["rows"]
    if [(r["project"], r["block"]) for r in rows] != list(product(PROJECTS,range(7))):
        raise ValueError("Incomplete panel")
    for r in rows:
        p = r["project"]
        weights = train(p, old)
        ref = next(t for t in old if t["project"]==p and t["step"]=="cold")
        methods = list(METHODS)
        rng.shuffle(methods)
        if list(r["runs"]) != methods or r["digests"] != [ref["binary"],ref["stdout"]]:
            raise ValueError("Schedule or artifact drift")
        for m, t in r["runs"].items():
            actions = t["actions"]
            if (set(actions) != set(weights) | {"program"} or t["wall"] != t["build"]+t["test"]
                    or min(t["build"],t["test"]) <= 0):
                raise ValueError("Incomplete build")
            if m != "ninja":
                order = sorted(weights)
                if m == "longest":
                    order.sort(key=lambda k: -weights[k])
                if list(actions) != [*order, "program"]:
                    raise ValueError("Submission order drift")
            start, duration = actions["program"]
            if start < max(sum(actions[obj]) for obj in weights) or start+duration > t["build"]:
                raise ValueError("Invalid link interval")


def render(rows):
    audit(rows)
    print("# D11 · cold builds, four workers")
    print("\nRatios above one favor longest predicted duration first. Ranges span seven paired blocks.")
    print("\n| Project | Lexical / longest | Ninja / longest | Longest beats lexical | Longest beats Ninja |")
    print("|:--|--:|--:|--:|--:|")
    for p in PROJECTS:
        runs = [r["runs"] for r in rows if r["project"]==p]
        values = [[t[m]["wall"]/t["longest"]["wall"] for t in runs] for m in ("lexical", "ninja")]
        print("|",p,"|"," | ".join(f"{median(v):.3f} [{min(v):.3f}, {max(v):.3f}]" for v in values),
              "|"," | ".join(str(sum(x>1 for x in v))+"/7" for v in values),"|")
    print("\n## Median stage times in milliseconds")
    print("\nCompile span is the interval from first object start to last object completion.")
    print("Lower bound uses measured durations and assumes each task keeps its cost under rescheduling.")
    print("\n| Project | Method | Wall | Build | Compile span | Lower bound | Link | Run |")
    print("|:--|:--|--:|--:|--:|--:|--:|--:|")
    for p,m in product(PROJECTS,METHODS):
        times = []
        for r in rows:
            if r["project"] != p:
                continue
            t = r["runs"][m]
            objects = [v for k,v in t["actions"].items() if k.endswith(".o")]
            costs = [d for _,d in objects]
            span = max(map(sum,objects))-min(s for s,_ in objects)
            times.append([t["wall"], t["build"], span, max(max(costs), sum(costs)/4),
                          t["actions"]["program"][1], t["test"]])
        print(f"| {p} | {m} |", " | ".join(f"{median(col)/1e6:.2f}" for col in zip(*times)), "|")


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"order.json"
    render(json.loads(path.read_text()))
