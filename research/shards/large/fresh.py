"""D92. Single-panel transfer of asynchronous dispatch to new index modules."""

import sys
from pathlib import Path

from . import stream
from .frame import main
from .replica import run_job
from .residual import SCI, SCI_NEW
from .run import FRESH_PANEL as PANEL
from .run import NUMERICAL_PANEL
from .sklearn_transfer import main as transfer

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


def job(base, source, ref, method, *, panel=PANEL):
    if method in stream.POLICIES:
        return stream.trial(base, ref, method, panel)
    return run_job(base, source, ref, method, panel)


if __name__ == "__main__":
    if sys.argv[2:] == ["scipy"]:
        transfer(
            Path(sys.argv[1]),
            panel=NUMERICAL_PANEL,
            methods=METHODS,
            seed=2117,
            job=job,
            old=SCI,
            new=SCI_NEW,
        )
    elif len(sys.argv) == 2:
        main(Path(sys.argv[1]), panel=PANEL, methods=METHODS, seed=SEED, run_job=job)
    else:
        raise ValueError("Expected output directory and optional scipy")
