"""Rebuild projected change masks from path history without checking out code."""
from collections import Counter
import json
from pathlib import Path
import subprocess

from research.history.prepare import ROOT

HERE = Path(__file__).parent


def project(name, tip):
    repo = ROOT / "build/upstream" / name
    raw = subprocess.check_output(["git", "-C", repo, "log", "--first-parent", "-200",
                                   "--diff-merges=first-parent", "--no-renames",
                                   "--format=%x00%H", "--name-only", "-z", tip])
    # Parse commit IDs separately to avoid ambiguities in quoted filenames.
    ids = subprocess.check_output(["git", "-C", repo, "rev-list", "--first-parent",
                                   "-200", tip]).splitlines()
    if len(ids) != 200:
        raise ValueError("Need 200 commits")
    tree = []
    for commit in ids:
        _, raw = raw.split(b"\0" + commit + b"\0", 1)
        names = raw.partition(b"\0\0")[0].removeprefix(b"\n")
        tree.append(set(names.split(b"\0")) - {b""})
    tree.reverse()
    counts = Counter(p for change in tree[:100] for p in change)
    keys = sorted(counts, key=lambda k: (-counts[k], k))[:12]
    if len(keys) != 12:
        raise ValueError("Insufficient paths")
    return {"paths": [p.decode() for p in keys],
            "masks": [sum(1 << i for i, p in enumerate(keys) if p in change) for change in tree]}


if __name__ == "__main__":
    tips = json.loads((HERE / "tips.json").read_text())
    print(json.dumps({n: project(n, t) for n, t in tips.items()}, indent=2))
