"""D54. Replay registered pandas dependency failures with verified partial queues."""

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from .replay import METHODS as PREVIOUS
from .replay import PANEL, ROOT, measure
from .replay import extra as baseline
from .reserve import job

METHODS = [*PREVIOUS, "reserve", "reserve_first"]


def extra(base, profiles, ref, method, priority):
    if method in PREVIOUS:
        return baseline(base, profiles, ref, method, priority)
    return job(base, profiles, ref, "reserve", PANEL, feedback=True, priority=priority)


if __name__ == "__main__":
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        data = measure(Path(tmp), methods=METHODS, seed=2079, extra=extra)
    with Path(sys.argv[1]).open("x") as out:
        json.dump(data, out, separators=(",", ":"))
        out.write("\n")
