"""D194–195. Use all prior timing vectors when deciding how many workers share a file."""

import sys
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

from . import series, steal, stream
from .frontier import inputs
from .groupby import files
from .learn import encode
from .route import positions
from .run import ROOT

ARMS = ["median", "whole", "three", "adaptive"]


PANELS = ("pooled", "optimize")


def dataset(project):
    if project == "pooled":
        return inputs(project)
    if project == "optimize":
        from .frontier_report import archive
        from .optimize import validate

        data = archive(project)
        return validate(data["source"], data["target"])
    raise ValueError("Unknown width panel")


def bounds(profile, leader):
    groups = positions(profile["ids"])
    indexes = groups[leader]
    if len(profile["samples"]) != 3 or len(groups) < 4:
        raise ValueError("Missing timing scenarios")
    risk = {w: Fraction() for w in range(1, min(len(indexes), 3) + 1)}
    for sample in profile["samples"]:
        times = sample["us"]
        sums = {f: sum(times[i] for i in g) for f, g in groups.items()}
        peaks = {
            w: max(sum(times[i] for i in indexes[j::w]) for j in range(w)) for w in risk
        }
        for rate in (50, 500):
            setup = rate * len(indexes)
            total = sum(sums.values()) + rate * len(times)
            other = max(
                t + rate * len(groups[f]) for f, t in sums.items() if f != leader
            )
            for w, peak in peaks.items():
                score = max(3 * max(other, peak + setup), total + (w - 1) * setup)
                risk[w] = max(risk[w], Fraction(score, total))
    return risk


def dispatch(panel, profile, arm):
    costs = files(profile, dispatch=0)
    ranked = stream.order(
        panel, {f: [x + c for x in v] for f, (v, c) in costs.items()}, "stream"
    )
    if arm == "adaptive":
        scores = bounds(profile, ranked[0])
        width = min(scores, key=scores.get)
    else:
        width = {"whole": False, "three": 3}[arm]
    return ranked, width


def trial(base, panel, ref, arm, profile):
    if arm == "median":
        return series.trial(base, profile, ref, arm, panel)
    return stream.trial(
        base, ref, "stream_bytes", panel, dispatch=lambda: dispatch(panel, profile, arm)
    )


if __name__ == "__main__":
    project = sys.argv[2] if len(sys.argv) > 2 else "pooled"
    with (
        TemporaryDirectory(dir=ROOT / "build") as tmp,
        Path(sys.argv[1]).open("xb") as f,
    ):
        f.write(
            encode(
                steal.experiment(
                    dataset(project),
                    Path(tmp),
                    10194 + PANELS.index(project),
                    ARMS,
                    set(ARMS),
                    trial,
                )
            )
        )
