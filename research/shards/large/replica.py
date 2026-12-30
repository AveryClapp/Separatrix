"""D36. Select replicas by simulating actual cyclic source assignments."""

import json
import sys
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from .frame import ROOT, measure, trial
from .groupby import whole
from .route import positions, routed_trial
from .run import LIB_PANEL as PANEL

METHODS = ["cyclic", "bytes", "median", "lpt", "protocol_beam", "selective"]
SOURCE = {"numpy": "2.2.5", "scipy": "1.15.2"}
TARGET = {"numpy": "2.3.1", "scipy": "1.15.2"}


def lpt(source):
    return whole(source, dispatch=0)


def contributions(source, indices):
    """Flatten each subset's predicted costs in observation then worker order."""
    choices = {}
    for mask in range(1, 8):
        workers = [w for w in range(3) if mask & (1 << w)]
        chunks = {w: indices[j :: len(workers)] for j, w in enumerate(workers)}
        loads = tuple(
            50 * len(indices) + sum(s["us"][i] for i in chunks[w]) if w in chunks else 0
            for s in source["samples"]
            for w in range(3)
        )
        choices[mask] = (loads, len(workers) * len(indices))
    return choices


def peak_costs(times, indices):
    """Maximum assigned duration on each worker for every cyclic split."""
    peaks = {}
    for mask in range(1, 8):
        workers = [w for w in range(3) if mask & (1 << w)]
        peak = [0] * 3
        for j, w in enumerate(workers):
            peak[w] = max((times[i] for i in indices[j :: len(workers)]), default=0)
        peaks[mask] = tuple(peak)
    return peaks


def worst_load(loads, peaks):
    return max(t + p for t, p in zip(loads, peaks))


def selective(source, *, stress=False):
    """Improve the maximum scenario load, then reduce duplicate collection."""
    groups = positions(source["ids"])
    if len(groups) < 3 or not source["samples"]:
        raise ValueError("Need at least three files and one observation")
    initial = lpt(source)
    masks = [1 << initial[f][0] for f in groups]
    choices = [contributions(source, g) for g in groups.values()]
    if stress:
        if len(source["samples"]) != 1:
            raise ValueError("Stress model expects one observation")
        peaks = [peak_costs(source["samples"][0]["us"], g) for g in groups.values()]
    for _ in range(2 * len(groups)):
        current = [c[m] for c, m in zip(choices, masks)]
        totals = tuple(map(sum, zip(*(v for v, n in current))))
        entries = sum(n for _, n in current)
        best = (max(totals), entries)
        if stress:
            active = [p[m] for p, m in zip(peaks, masks)]
            best = (worst_load(totals, tuple(map(max, zip(*active)))), entries)
        move = None
        for i, ((old, n), options) in enumerate(zip(current, choices)):
            remaining = [x - y for x, y in zip(totals, old)]
            if stress:
                others = tuple(map(max, zip(*(active[:i] + active[i + 1 :]))))
            for mask, (new, count) in options.items():
                loads = [x + y for x, y in zip(remaining, new)]
                if min(loads) == 0:
                    continue
                limit = max(loads)
                if stress:
                    limit = worst_load(loads, map(max, others, peaks[i][mask]))
                score = (limit, entries - n + count)
                if score < best:
                    best = score
                    move = i, mask
        if move is None:
            break
        masks[move[0]] = move[1]
    return {f: [w for w in range(3) if m & (1 << w)] for f, m in zip(groups, masks)}


def run_job(base, source, ref, method, panel=PANEL):
    if method in ("lpt", "selective"):
        return routed_trial(
            base,
            source,
            ref,
            "static",
            panel=panel,
            router=lpt if method == "lpt" else selective,
        )
    return trial(base, source, ref, method, panel)


def main(folder):
    packages = {p: version(p) for p in SOURCE}
    if packages not in (SOURCE, TARGET):
        raise ValueError("Environment drift")
    folder.mkdir(exist_ok=True)
    path = folder / ("source.json" if packages == SOURCE else "target.json")
    if path.exists():
        raise FileExistsError(path)
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        data = measure(
            Path(tmp),
            None if packages == SOURCE else folder / "source.json",
            panel=PANEL,
            methods=METHODS,
            seed=2061,
            run_job=run_job,
        )
    with path.open("x") as f:
        json.dump({"packages": packages, **data}, f, separators=(",", ":"))
        f.write("\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
