"""D92. Single-panel transfer of asynchronous dispatch to new index modules."""

import sys
from pathlib import Path

from . import stream
from .frame import main
from .replica import run_job
from .run import FRESH_PANEL as PANEL

SEED = 2116
METHODS = [
    "cyclic",
    "bytes",
    "median",
    "lpt",
    "stream_bytes",
    "stream_bytes_top",
    "pilot",
    "scout",
]


def job(base, source, ref, method):
    if method in stream.POLICIES:
        return stream.trial(base, ref, method, PANEL)
    return run_job(base, source, ref, method, PANEL)


if __name__ == "__main__":
    main(Path(sys.argv[1]), panel=PANEL, methods=METHODS, seed=SEED, run_job=job)
