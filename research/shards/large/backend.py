"""D24. Use backend aliases only for prediction, never test selection."""

import json
import sys
from collections import Counter
from importlib.metadata import version
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from .forward import ROOT, TARGET, assign, trial
from .forward_report import read

METHODS = ["hybrid", "matched", "scenario"]


def alias(node):
    prefix, sep, params = node.partition("[")
    if sep and params == "numpy]":
        return prefix
    if sep and params.startswith("numpy-") and params.endswith("]"):
        return prefix + "[" + params[len("numpy-") :]
    return node


def prediction_ids(prior, ids):
    reserved = set(prior)
    unused = reserved.difference(ids)
    options = [alias(n) if n not in reserved else n for n in ids]
    counts = Counter(options)
    return [
        a if a in unused and counts[a] == 1 and n not in reserved else n
        for n, a in zip(ids, options)
    ]


def extended_ids(prior, ids):
    """Reserve exact and D24 matches before trying backend label rotation."""
    prior = set(prior)
    mapped = prediction_ids(prior, ids)
    unused = set(prior).difference(mapped)
    candidates = {}
    for i, node in enumerate(ids):
        prefix, sep, params = node.partition("[numpy-")
        if sep and params.endswith("]") and mapped[i] == node and node not in prior:
            candidate = prefix + "[" + params[:-1] + "-numpy]"
            if candidate in unused:
                candidates[i] = candidate
    counts = Counter(candidates.values())
    for i, candidate in candidates.items():
        if counts[candidate] == 1:
            mapped[i] = candidate
    return mapped


def planner(source, ids, method):
    if method == "cyclic":
        return [list(range(w, len(ids), 3)) for w in range(3)]
    if method in ("first", "median", "scenarios"):
        from .reuse import place

        return place(source, ids, method)
    if method in ("extended", "energy"):
        mapped = extended_ids(source["ids"], ids)
        return assign(source, mapped, "protocol" if method == "energy" else "hybrid")
    if method == "hybrid":
        return assign(source, ids, "hybrid")
    mapped = prediction_ids(source["ids"], ids)
    return assign(source, mapped, "protocol" if method == "scenario" else "hybrid")


def measure():
    if any(version(p) != v for p, v in TARGET.items()):
        raise ValueError("Incorrect target versions")
    panel = read()["scipy"]
    ref = {k: panel["target"][k] for k in ("ids", "outcomes")}
    rng = Random(2049)
    rows = []
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        for i in range(7):
            methods = METHODS.copy()
            rng.shuffle(methods)
            rows.append(
                {
                    m: trial(Path(tmp), "scipy", panel["source"], ref, m, planner)
                    for m in methods
                }
            )
            print(i, flush=True)
    return rows


if __name__ == "__main__":
    data = measure()
    with Path(sys.argv[1]).open("x") as out:
        json.dump(data, out, separators=(",", ":"))
        out.write("\n")
