"""D15 schedule and build action audit."""
import json
from pathlib import Path
from random import Random
from statistics import median
import sys

from .cmake_panel import ARMS, METHODS, STEPS, TESTS
from .run import HERE


def audit(data, parallel=False):
    arms = ARMS if parallel else METHODS
    rows, sizes = data["rows"], data["sizes"]
    if len(rows)!=7*len(arms) or len(sizes)!=14 or min(sizes.values())<=0 or data["configuration"]<=0:
        raise ValueError("Incomplete experiment")
    if len(data["digests"])!=len(TESTS)*(2 if parallel else 1) or len(set(data["digests"][:5]))!=5 or not all(len(bytes.fromhex(h))==32 for h in data["digests"]):
        raise ValueError("Invalid digest inventory")
    rng, shuffle, inventory = Random(2041 if parallel else 2039), Random(2040), {}
    for block in range(7):
        methods = list(arms)
        rng.shuffle(methods)
        for i, arm in enumerate(methods):
            method = arm.split("-")[0]
            r = rows[len(arms)*block+i]
            order = list(sizes)
            if method == "shuffle":
                shuffle.shuffle(order)
            elif method == "size":
                order.sort(key=lambda p:(-sizes[p],p))
            if (r["method"],r["block"],r["order"]) != (arm,block,order):
                raise ValueError("Declaration or block mismatch")
            if list(r["steps"])!=list(STEPS) or (r["plan"]>0) != (method!="original"):
                raise ValueError("Incomplete timings")
            for step, t in r["steps"].items():
                if t["total"]!=t["build"]+t["tests"] or min(t["build"],t["tests"])<=0:
                    raise ValueError("Inconsistent clock")
                targets = set(t["actions_ms"])
                if inventory.setdefault(step,targets)!=targets:
                    raise ValueError("Different build actions")
                if step=="repeat":
                    if targets:
                        raise ValueError("Rebuilt on repeat")
                    continue
                if not {"tests/"+test for test in TESTS} <= targets:
                    raise ValueError("Missing link")
                objects = {k for k in targets if k.startswith("CMakeFiles/json-c.dir/")}
                if (step=="source" and objects!={"CMakeFiles/json-c.dir/json_object.c.o"}
                    or step=="header" and len(objects)<2 or step=="cold" and len(objects)!=14):
                    raise ValueError("Unexpected invalidation scope")


def render(data):
    audit(data)
    panel = {m:[r for r in data["rows"] if r["method"]==m] for m in METHODS}
    print("# D15 · json-c upstream CMake and CTest")
    print(f"\nOne-time configuration {data['configuration']/1e6:.1f} ms. Timings in ms.")
    print("\n| Window | Original / size | Size wins | Shuffle / size | Size wins |")
    print("|:--|--:|--:|--:|--:|")
    windows = {"Sequence": STEPS, "Cold": STEPS[:1], "Warm": STEPS[1:],
               "No change": STEPS[1:2], "Source": STEPS[2:3], "Header": STEPS[3:]}
    for label, steps in windows.items():
        totals = {m:[sum(r["steps"][s]["total"] for s in steps)+(r["plan"] if "cold" in steps else 0)
                     for r in panel[m]] for m in METHODS}
        cells = []
        for m in ("original","shuffle"):
            ratios = [x/y for x,y in zip(totals[m],totals["size"])]
            cells.extend([f"{median(ratios):.3f} [{min(ratios):.3f}, {max(ratios):.3f}]",
                          f"{sum(x>1 for x in ratios)}/7"])
        print("|",label,"|"," | ".join(cells),"|")
    print("\nRatios above one favor size order. Brackets span all seven paired blocks.")
    print("Graph rewriting is charged once to cold and included in sequence totals.")
    print("\n| Method | Step | Actions | Median build | Median tests | Median total |")
    print("|:--|:--|--:|--:|--:|--:|")
    for m in METHODS:
        for step in STEPS:
            trials = [r["steps"][step] for r in panel[m]]
            costs = [r["plan"] if step=="cold" else 0 for r in panel[m]]
            values = [median(t[k]+(0 if k=="tests" else fee) for t,fee in zip(trials,costs))
                      for k in ("build","tests","total")]
            print("|",m,"|",step,"|",len(trials[0]["actions_ms"]),"|",
                  " | ".join(f"{x/1e6:.2f}" for x in values),"|")


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"cmake-results.json"
    render(json.loads(path.read_text()))
