"""D10 matching-backend comparison. No compiler needed for the archived audit."""
from itertools import product
import json
from pathlib import Path
from random import Random
from statistics import median
import sys

from .run import HERE, METHODS, PROJECTS, STEPS
from .report import PHASES, TO_HIT, OBJECTS

ROSTER = (*METHODS, "plain_overlay")


def audit(rows):
    if [(r["project"], r["block"], r["step"]) for r in rows] != list(product(PROJECTS, range(5), STEPS)):
        raise ValueError("Wrong schedule")
    reference = {(r["project"], r["step"]): (r["binary"], r["stdout"])
                 for r in json.loads((HERE/"results.json").read_text())["rows"]}
    rng = Random(2033)
    for row in rows:
        names = list(ROSTER)
        rng.shuffle(names)
        p, step = row["project"], row["step"]
        if list(row["runs"]) != names or (row["binary"], row["stdout"]) != reference[p, step]:
            raise ValueError("Schedule or evidence drift")
        for m, t in row["runs"].items():
            overlay = m.endswith("overlay")
            hit = overlay and step in TO_HIT
            expected = (0 if hit or step in ("unchanged", "restore", "repeat") else
                        OBJECTS[p]+1 if step in ("cold", "size") else 2)
            if t["hit"] != hit or t["count"] != expected or len(t["actions_ms"]) != expected:
                raise ValueError((p,step,m,"action count",expected,t["count"]))
            if sum(t[k] for k in PHASES) != t["wall"] or min(t[k] for k in PHASES) < 0:
                raise ValueError("Incoherent time")
            if step == "repeat":
                storage = row["storage"][m]
                if storage["files"] <= 0 or bool(storage["artifacts"]) != overlay:
                    raise ValueError("Incorrect storage")


def render(rows):
    audit(rows)
    print("# D10 · separate object directories for each configuration")
    print("\n## Paired sequence ratios")
    print("\nValues above 1 favor the overlay. Brackets show the range of five paired ratios.")
    print("\n| Project | Overlay backend | Matched baseline / overlay | Fastest baseline / overlay |")
    print("|:--|:--|--:|--:|")
    details = []
    for p in PROJECTS:
        group = [r for r in rows if r["project"] == p]
        totals = {m: [sum(r["runs"][m]["wall"] for r in group if r["block"] == b)/1e6
                      for b in range(5)] for m in ROSTER}
        best = min(("ninja", "ccache"), key=lambda m: median(totals[m]))
        for base, layer in (("ninja","plain_overlay"), ("ccache","overlay")):
            def ratio(b):
                values = [x/y for x,y in zip(totals[b], totals[layer])]
                return f"{median(values):.3f} [{min(values):.3f}, {max(values):.3f}]"
            print(f"| {p} | {base} | {ratio(base)} | {best} {ratio(best)} |")
        for m in ROSTER:
            timings = [median(r["runs"][m]["wall"] for r in group if r["step"] == s)/1e6 for s in STEPS]
            sizes = [median(r["storage"][m][k] for r in group if r["step"] == "repeat")/1024
                     for k in ("files", "artifacts")]
            details.append([p, m, median(totals[m]), *timings, *sizes])
    print("\n## Median milliseconds and retained KiB")
    print("\nThe two rightmost columns report logical bytes divided by 1,024.")
    print("\n| Project | Method | Sequence |", " | ".join(STEPS), "| Files | Artifacts |")
    print("|:--|:--|" + "--:|" * 11)
    for p, m, *values in details:
        print(f"| {p} | {m} |", " | ".join(f"{x:.2f}" for x in values), "|")


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"configs.json"
    render(json.loads(path.read_text())["rows"])
