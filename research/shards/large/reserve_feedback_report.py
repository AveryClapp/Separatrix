"""D54. Check expected failures and dynamic dispatch in one audit."""

import gzip
import json
import sys
from functools import partial
from pathlib import Path
from statistics import median

from .replay_report import HERE
from .replay_report import render as report
from .reserve import reconstruct, shared_file
from .reserve_feedback import METHODS


def archive():
    with gzip.open(HERE / "reserve_feedback.json.gz", "rt") as f:
        return json.load(f)


def render(data):
    dynamic = {
        "reserve": partial(reconstruct, method="reserve"),
        "reserve_first": partial(reconstruct, method="reserve", priority="dateutil"),
    }
    report(
        data,
        methods=METHODS,
        seed=2079,
        dynamic=dynamic,
        title="D54 · pandas dependency feedback with partial collection",
        comparisons=[("reserve_first", METHODS[:-1])],
    )
    print("\nMedian summed claim times are included in wall.\n")
    for m in dynamic:
        jobs = [r[m] for r in data["rows"]]
        claims = median(sum(r["dispatch_ns"] for r in j["runs"]) for j in jobs)
        print(
            f"* {m} — {shared_file(jobs[0]['routes'])}, {len(jobs[0]['trace'])} batches, {claims / 1e6:.2f} ms of claims."
        )


if __name__ == "__main__":
    render(
        json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else archive()
    )
