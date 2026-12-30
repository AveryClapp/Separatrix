"""D110–112. Paired cost of reusing warning configuration."""

import gzip
import json
import sys
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from . import live
from .learn import ROOT, encode

METHODS = ["median", "scout", "cached_scout", "robust", "cached_robust"]
PANELS = ("index", "numerical", "mixed")


def history(project):
    if project not in PANELS:
        raise ValueError("Unknown panel")
    return live.history(project, live.archive(project) if project == "mixed" else {})


def measure(project):
    prior = history(project)
    with TemporaryDirectory(dir=ROOT / "build") as temp:
        return live.measure(
            Path(temp), project, None, methods=METHODS, seed_offset=1300, prior=prior
        )


def verify(data, project):
    return live.verify(
        data, project, methods=METHODS, seed_offset=1300, prior=history(project)
    )


def render(data, project):
    prior = verify(data, project)
    print(f"# D{110 + PANELS.index(project)} · {project} warning configuration")
    print(
        f"\nAll 35 jobs matched {len(data['oracle']['ids']):,} target verdicts. Medians in ms. Plan sums workers, phase and residual use the longest process. Scratch includes read and source calibration. Hits and misses sum workers per job.\n"
    )
    print(
        "| Method | Prepare | Plan | Phase | Residual | Process sum | Warm | Read | Prior | Scratch | Hits | Misses |"
    )
    print("|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|")
    warm = {}
    for m in METHODS:
        samples = []
        warm[m] = []
        for i, row in enumerate(data["rows"]):
            t = row[m]["job"]
            cost = row[m]["load_ns"]
            if m == "median":
                write = (
                    data["write_ns"]
                    if project == "mixed"
                    else prior["target"]["costs"]["all"][0]
                )
                calibration = sum(j["wall_ns"] for j in prior["source"]["jobs"]) + write
            elif m.endswith("robust"):
                calibration = prior["source"]["telemetry"][i]["record"]["wall_ns"]
            else:
                calibration = 0
            times = live.timing(
                {"jobs": [t], "wall_ns": t["wall_ns"]}, cost, calibration
            )
            counts = [
                sum(r.get("filter_counts", [0, 0])[k] for r in t["runs"])
                for k in range(2)
            ]
            samples.append([*times[:6], cost, calibration, times[-1], *counts])
            warm[m].append(t["wall_ns"])
        cols = [median(col) for col in zip(*samples)]
        print(
            f"| {m} | "
            + " | ".join(f"{x / 1e6:.3f}" for x in cols[:-2])
            + f" | {cols[-2]} | {cols[-1]} |"
        )
    print("\nPaired warm time saved by the first method.\n")
    for a, b in [
        ("cached_scout", "scout"),
        ("cached_robust", "robust"),
        ("cached_robust", "median"),
        ("cached_robust", "cached_scout"),
    ]:
        wins, gain, lo, hi = live.compare(warm[b], warm[a])
        print(f"* {a} vs {b}, {wins}/7 wins, {gain:.2%} [{lo:.2%}, {hi:.2%}]")


def archive(project):
    with gzip.open(live.HERE / f"filter_{project}.json.gz", "rt") as f:
        return json.load(f)


if __name__ == "__main__":
    project = sys.argv[1]
    if len(sys.argv) == 2:
        data = archive(project)
    else:
        path = Path(sys.argv[2])
        if path.exists():
            data = json.loads(path.read_bytes())
        else:
            data = measure(project)
            with path.open("xb") as f:
                f.write(encode(data))
    render(data, project)
