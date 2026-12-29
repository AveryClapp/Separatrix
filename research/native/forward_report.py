"""Validate and summarize the forward-only panel without fetching sources."""
from itertools import product
import json
from pathlib import Path
from random import Random
from statistics import median
import sys

from .history import TIP, TESTS
from .run import HERE, METHODS

REVISIONS = ("e84f7bf", "e0efebd", "d5212c1", "ae9a0cb", "2db966f", "7eb1ed2")


def audit(rows):
    rng = Random(2032)
    if [(r["block"], r["rev"][:7]) for r in rows] != list(product(range(5), REVISIONS)):
        raise ValueError("Wrong history")
    for i, row in enumerate(rows):
        methods = list(METHODS)
        rng.shuffle(methods)
        if list(row["runs"]) != methods:
            raise ValueError("Incorrect method order")
        base = rows[i%6]
        if any(row[k] != base[k] for k in ("rev", "changes", "digests")) or len(row["digests"]) != 4:
            raise ValueError("Block drift")
        if i%6 == 5 and row["rev"] != TIP:
            raise ValueError("Wrong tip")
        if i%6 == 1 and (row["changes"] or row["digests"] != rows[0]["digests"]):
            raise ValueError("Unexpected documentation effect")
        for m, t in row["runs"].items():
            if t["hit"] != (m == "overlay" and i%6 == 1):
                raise ValueError("Unexpected hit")
            if sum(t[p] for p in ("scan","build","test","admit")) != t["wall"]:
                raise ValueError("Stage drift")
            if list(t["scripts_ns"]) != list(TESTS) or not all(0 < x <= t["test"] for x in t["scripts_ns"].values()):
                raise ValueError("Missing script timing")
            if len(t["actions_ms"]) != (34, 0, 4, 2, 2, 3)[i%6]:
                raise ValueError("Incorrect Ninja actions")


def render(rows):
    audit(rows)
    print("# D9 · forward-only Lua builds")
    print("\nPaired blocks. Wall time in ms. Ratios above 1 favor the overlay.")
    print("\n| Window | Method | Block 1 | Block 2 | Block 3 | Block 4 | Block 5 | Median method / overlay |")
    print("|:--|:--|--:|--:|--:|--:|--:|--:|")
    for start, label in ((0, "All"), (1, "Warm"), (2, "Code edits")):
        totals = {m: [sum(r["runs"][m]["wall"] for r in rows[b*6+start:b*6+6])/1e6
                      for b in range(5)] for m in METHODS}
        for m in METHODS:
            ratio = median(x/y for x,y in zip(totals[m], totals["overlay"]))
            print(f"| {label} | {m} |", " | ".join(f"{t:.2f}" for t in totals[m]), f"| {ratio:.3f} |")
    print("\n## Per-commit medians in milliseconds")
    print("\nTests run concurrently. Child CPU sums user and system time across processes.")
    print("\n| Commit | Method | Total | Scan | Build and read | Test wall | vararg | utf8 | pm | Child CPU |")
    print("|:--|:--|--:|--:|--:|--:|--:|--:|--:|--:|")
    for i, rev in enumerate(REVISIONS):
        for m in METHODS:
            group = [r["runs"][m] for r in rows[i::6]]
            values = [median(t[k] for t in group)/1e6 for k in ("wall","scan","build","test")]
            values.extend(median(t["scripts_ns"][k] for t in group)/1e6 for k in TESTS)
            values.append(median(t["child_user_s"]+t["child_system_s"] for t in group)*1000)
            print(f"| [{rev}](https://github.com/lua/lua/commit/{rows[i]['rev']}) | {m} |",
                  " | ".join(f"{v:.2f}" for v in values), "|")


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"history.json"
    render(json.loads(path.read_text()))
