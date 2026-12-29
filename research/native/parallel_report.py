"""Compare graph permutations at two test worker counts, using paired block totals."""
import json
from pathlib import Path
from statistics import median
import sys

from .cmake_panel import ARMS, STEPS
from .cmake_report import audit
from .run import HERE


def render(data):
    audit(data, parallel=True)
    panel = {m:[r for r in data["rows"] if r["method"]==m] for m in ARMS}
    print("# D16 · json-c under serial and parallel CTest")
    print("\nTime ratios above 1 favor the right-hand method. Ranges span seven paired blocks.")
    print("\n| Window | Comparison | Ratio | Range | Wins |")
    print("|:--|:--|--:|--:|--:|")
    for label,steps in (("Sequence",STEPS), ("Cold",STEPS[:1]), ("Warm",STEPS[1:])):
        totals = {m:[sum(r["steps"][s]["total"] for s in steps)+(r["plan"] if "cold" in steps else 0)
                     for r in panel[m]] for m in ARMS}
        for left,right in (("original-4","size-4"),("original-1","size-1"),
                           ("original-1","original-4"),("size-1","size-4")):
            ratios = [a/b for a,b in zip(totals[left],totals[right])]
            print(f"| {label} | {left} / {right} | {median(ratios):.3f} | "
                  f"{min(ratios):.3f}–{max(ratios):.3f} | {sum(x>1 for x in ratios)}/7 |")
    print("\n## Stage medians in ms")
    print("\nThe suffix is the CTest worker count. Ninja always uses four workers.")
    print("\n| Method | Graph rewrite | Builds | Tests | Sequence |")
    print("|:--|--:|--:|--:|--:|")
    for m, rows in panel.items():
        values = [[r["plan"],sum(s["build"] for s in r["steps"].values()),
                   sum(s["tests"] for s in r["steps"].values())] for r in rows]
        print("|",m,"|"," | ".join(f"{median(col)/1e6:.2f}" for col in zip(*(v+[sum(v)] for v in values))),"|")


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"parallel.json"
    render(json.loads(path.read_text()))
