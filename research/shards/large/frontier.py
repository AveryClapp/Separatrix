"""D187–191. Hedge early dispatch against divergent workload rankings."""

import sys
from math import lcm
from pathlib import Path
from tempfile import TemporaryDirectory

from . import bytecode_study, live, series, steal, steal_report, stream
from .groupby import files
from .learn import encode
from .run import ROOT

PANELS = ("union", "graph", "numerical", "pooled", "fanout")
ARMS = ["median", "live", "peak", "frontier"]
CALIBRATED = {"median", "peak", "frontier"}


def inputs(project):
    if project == "union":
        return steal.inputs(project, steal_report.archive(project)["source"])
    if project == "fanout":
        return steal.inputs(project)
    data, pins = bytecode_study.inputs(project)
    ref = {k: data["target"][k] for k in ("ids", "outcomes")}
    return live.STUDIES[project][0], data["source"], ref, pins


def hedge(names, vectors):
    """Minimize the next worst normalized prefix shortfall with exact ties."""
    remaining = list(names)
    if not remaining or len(set(names)) != len(names) or set(names) != set(vectors):
        raise ValueError("File drift")
    n = len(vectors[names[0]])
    if not n or any(
        len(v) != n or any(type(x) is not int or x <= 0 for x in v)
        for v in vectors.values()
    ):
        raise ValueError("Invalid scenarios")
    totals = list(map(sum, zip(*vectors.values())))
    unit = lcm(*totals)
    weights = {
        f: tuple(x * (unit // total) for x, total in zip(v, totals))
        for f, v in vectors.items()
    }
    ideals = [sorted(column, reverse=True) for column in zip(*weights.values())]
    deficit = [0] * n
    result = []
    for increment in zip(*ideals):
        target = [x + y for x, y in zip(deficit, increment)]

        def score(f, target=target):
            gaps = [x - y for x, y in zip(target, weights[f])]
            return max(gaps), sum(gaps)

        best = min(remaining, key=score)
        deficit = [x - y for x, y in zip(target, weights[best])]
        remaining.remove(best)
        result.append(best)
    return result


def order(panel, features, profile, arm):
    names = panel[1]
    ranked = stream.order(panel, features, "stream_bytes")
    if arm == "live":
        return ranked
    if arm not in ("peak", "frontier") or len(profile["samples"]) != 3:
        raise ValueError("Unexpected policy or history")
    history = {
        f: [x + c for x in v] for f, (v, c) in files(profile, dispatch=0).items()
    }
    if arm == "peak":
        return stream.order(panel, history, "stream")
    if set(history) != set(names):
        raise ValueError("History drift")
    return hedge(names, {f: history[f] + features[f] for f in names})


def trial(base, panel, ref, arm, profile):
    if arm == "median":
        return series.trial(base, profile, ref, arm, panel)
    if arm == "live":
        return stream.trial(base, ref, "stream_bytes", panel)
    return stream.trial(
        base,
        ref,
        "stream_bytes",
        panel,
        bundle_dispatch=lambda features: (order(panel, features, profile, arm), 1),
    )


if __name__ == "__main__":
    project = sys.argv[1]
    seed = 10187 + PANELS.index(project)
    with (
        TemporaryDirectory(dir=ROOT / "build") as tmp,
        Path(sys.argv[2]).open("xb") as f,
    ):
        f.write(
            encode(
                steal.experiment(
                    inputs(project), Path(tmp), seed, ARMS, CALIBRATED, trial
                )
            )
        )
