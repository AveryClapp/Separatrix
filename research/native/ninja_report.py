"""D14 offline audit and paired wall summaries."""
from itertools import product
import json
from pathlib import Path
from random import Random
from statistics import median
import sys

from .ninja_order import HERE, METHODS, NAMES, references


def audit(rows):
    if [(r["project"], r["block"]) for r in rows] != list(product(NAMES, range(7))):
        raise ValueError("Incomplete project panel")
    rng, shuffle = Random(2037), Random(2038)
    refs, frozen = references(), {}
    for row in rows:
        name, sizes = row["project"], row["sizes"]
        methods = list(METHODS)
        rng.shuffle(methods)
        if row["digests"] != refs[name] or list(row["runs"]) != methods:
            raise ValueError("Artifact or schedule mismatch")
        if sizes != frozen.setdefault(name, sizes) or not sizes or min(sizes.values()) <= 0:
            raise ValueError("Inconsistent sources")
        for method, t in row["runs"].items():
            paths = sorted(sizes)
            if method == "shuffle":
                shuffle.shuffle(paths)
            if method == "size":
                paths.sort(key=lambda p: -sizes[p])
            if t["order"] != paths or set(t["actions"]) != {p[:-2]+".o" for p in paths} | {"program"}:
                raise ValueError("Declaration order or action set mismatch")
            if (t["total"] != t["wall"]+t["plan"] or t["wall"] != t["build"]+t["test"]
                    or min(t[k] for k in ("plan","noop","test","build")) <= 0):
                raise ValueError("Clock error")
            if t["actions"]["program"][0] < max(sum(v) for k,v in t["actions"].items() if k.endswith(".o")):
                raise ValueError("Link started too early")


def render(rows):
    audit(rows)
    print("# D14 · same Ninja executor, different declaration order")
    print("\nPaired total ratios above one favor size ordering. Brackets span seven blocks.")
    print("\n| Project | Lexical / size | Wins | Shuffle / size | Wins |")
    print("|:--|--:|--:|--:|--:|")
    passed = True
    for name in NAMES:
        panel = [r["runs"] for r in rows if r["project"] == name]
        cells = []
        for method in ("lexical", "shuffle"):
            ratios = [t[method]["total"]/t["size"]["total"] for t in panel]
            wins = sum(r>1 for r in ratios)
            cells.extend([f"{median(ratios):.3f} [{min(ratios):.3f}, {max(ratios):.3f}]", f"{wins}/7"])
            passed &= median(ratios)>1 and wins>3
        print("|", name, "|", " | ".join(cells), "|")
    print("\nPanel rule", "PASS" if passed else "MISS")
    print("\n## Median milliseconds")
    print("\nTotal includes graph rewriting, build and test. No-op dispatch is separate.")
    print("Last column measures the start time of the largest source relative to the first compile.")
    print("\n| Project | Order | Total | Rewrite | Build | Test | No-op | Largest starts |")
    print("|:--|:--|--:|--:|--:|--:|--:|--:|")
    for name, method in product(NAMES, METHODS):
        records = [r for r in rows if r["project"] == name]
        sizes = records[0]["sizes"]
        obj = min(sizes, key=lambda p:(-sizes[p],p))[:-2]+".o"
        trials = [r["runs"][method] for r in records]
        values = [median(t[k] for t in trials) for k in ("total","plan","build","test","noop")]
        values.append(median(t["actions"][obj][0]-min(v[0] for v in t["actions"].values()) for t in trials))
        print("|", name, "|", method, "|", " | ".join(f"{v/1e6:.3f}" for v in values), "|")


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"declarations.json"
    render(json.loads(path.read_text()))
