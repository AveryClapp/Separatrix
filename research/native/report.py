"""Offline D8 audit. Time ratios always use paired block totals."""
import json
from itertools import product
from pathlib import Path
from random import Random
from statistics import median
import sys

from .run import HERE, METHODS, PROJECTS, STEPS

PHASES = ("scan", "build", "copy", "test", "admit")
TO_HIT = {"unchanged", "revert", "restore", "repeat"}
OBJECTS = {"zlib": 16, "lua": 33, "lz4": 6}


def audit(rows, *, initial=False):
    schedule = list(product(PROJECTS, range(5), STEPS))
    if [(r["project"], r["block"], r["step"]) for r in rows] != schedule:
        raise ValueError("Incomplete design")
    rng = Random(2031)
    expected = {}
    for r in rows:
        names = list(METHODS)
        rng.shuffle(names)
        if names != list(r["runs"]):
            raise ValueError("Incorrect order")
        p, s = r["project"], r["step"]
        version = {"unchanged": "cold", "revert": "cold", "restore": "cold", "repeat": "new"}.get(s, s)
        pair = r["binary"], r["stdout"]
        if pair != expected.setdefault((p, version), pair):
            raise ValueError("Output mismatch across blocks or repeated versions")
        for m, t in r["runs"].items():
            if sum(t[k] for k in PHASES) != t["wall"] or min(t[k] for k in PHASES) < 0:
                raise ValueError("Inconsistent phase totals")
            hit = m == "overlay" and s in TO_HIT
            if t["hit"] != hit:
                raise ValueError("Unexpected reuse")
            actions = t["actions_ms"]
            missing = initial and p == "lua" and s == "new" and m != "overlay"
            if not initial and (t["count"] != len(actions) or t["parent_cpu_ns"] < 0
                                or min(t["children"].values()) < 0):
                raise ValueError("Invalid action count or resource profile")
            if hit or s in ("unchanged", "repeat") or missing:
                if actions:
                    raise ValueError("Unexpected rebuild")
            elif "program" not in actions or any(v < 0 for v in actions.values()):
                raise ValueError("Missing link or invalid log")
            elif s in ("cold", "size", "restore") and len(actions) != OBJECTS[p]+1:
                raise ValueError(f"Incomplete compilation for {p}/{s}")
    for p in PROJECTS:
        if len({expected[p, s][1] for s in ("cold", "edit", "new")}) != 3:
            raise ValueError("Missing banner changes")


def paired(rows, method, exclude=()):
    def total(m, b):
        return sum(r["runs"][m]["wall"] for r in rows
                   if r["block"] == b and r["step"] not in exclude)
    ratios = [total(method, b)/total("overlay", b) for b in range(5)]
    return median(ratios), min(ratios), max(ratios)


def render(rows):
    audit(rows)
    print("# D8 · native build and test profiles")
    print("\nRatios above one favor the overlay. Brackets span five paired blocks.")
    print("\n| Project | Ninja / overlay | ccache / overlay | ccache / overlay excluding both returns |")
    print("|:--|--:|--:|--:|")
    for p in PROJECTS:
        panel = [r for r in rows if r["project"] == p]
        ratios = [paired(panel, "ninja"), paired(panel, "ccache"),
                  paired(panel, "ccache", ("revert", "restore"))]
        print("|", p, "|", " | ".join(f"{mid:.3f} [{lo:.3f}, {hi:.3f}]" for mid, lo, hi in ratios), "|")
    initial = json.loads((HERE/"initial.json").read_text())["rows"]
    audit(initial, initial=True)
    print("\n## Initial timing run before the action log fix")
    print("\n| Project | Ninja / overlay | ccache / overlay | ccache / overlay excluding both returns |")
    print("|:--|--:|--:|--:|")
    for p in PROJECTS:
        panel = [r for r in initial if r["project"] == p]
        ratios = [paired(panel, "ninja"), paired(panel, "ccache"),
                  paired(panel, "ccache", ("revert", "restore"))]
        print("|", p, "|", " | ".join(f"{mid:.3f} [{lo:.3f}, {hi:.3f}]" for mid, lo, hi in ratios), "|")
    print("\n## Sequence wall times in milliseconds")
    print("\n| Project | Method | Block 1 | Block 2 | Block 3 | Block 4 | Block 5 |")
    print("|:--|:--|--:|--:|--:|--:|--:|")
    for p in PROJECTS:
        for m in METHODS:
            values = [sum(r["runs"][m]["wall"] for r in rows if r["project"] == p and r["block"] == b)
                      for b in range(5)]
            print("|", p, "|", m, "|", " | ".join(f"{v/1e6:.2f}" for v in values), "|")
    print("\n## Median resources per eight-step block")
    print("\nParent and child CPU in ms. OS block counters are operations, not bytes. "
          "Zero counters can reflect platform support or file caching.")
    print("\n| Project | Method | Parent | Child user | Child system | Input | Output | Minor faults | Major faults |")
    print("|:--|--:|--:|--:|--:|--:|--:|--:|--:|")
    for p, m in product(PROJECTS, METHODS):
        blocks = [[r["runs"][m] for r in rows if r["project"] == p and r["block"] == i] for i in range(5)]
        cpu = median(sum(t["parent_cpu_ns"] for t in b)/1e6 for b in blocks)
        values = [median(sum(t["children"][k] for t in b) for b in blocks)
                  for k in ("ru_utime","ru_stime","ru_inblock","ru_oublock","ru_minflt","ru_majflt")]
        print(f"| {p} | {m} | {cpu:.2f} | {values[0]*1000:.2f} | {values[1]*1000:.2f} |",
              " | ".join(str(x) for x in values[2:]), "|")
    print("\n## Median milliseconds per transition")
    print("\nColumns after total are independent medians. Compile is summed object-action time.")
    print("Compile and link are inside build and include scheduler overhead in action durations.")
    for p in PROJECTS:
        print(f"\n### {p}\n")
        print("| Step | Method | Total | Scan | Build | Copy | Test | Admit | Compile | Link |")
        print("|:--|:--|--:|--:|--:|--:|--:|--:|--:|--:|")
        for s, m in product(STEPS, METHODS):
            group = [r["runs"][m] for r in rows if r["project"] == p and r["step"] == s]
            vals = [median(t[k] for t in group)/1e6 for k in ("wall", *PHASES)]
            logs = [t["actions_ms"] for t in group]
            vals.extend([median(sum(v for k, v in a.items() if k.endswith(".o")) for a in logs),
                         median(a.get("program", 0) for a in logs)])
            print("|", s, "|", m, "|", " | ".join(f"{x:.3f}" for x in vals), "|")


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else HERE / "results.json"
    render(json.loads(path.read_text())["rows"])
