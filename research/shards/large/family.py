"""D50 and D51. Hold matched work fixed while batching new parameter siblings."""

import sys
from pathlib import Path

from .geometry import PANEL as SCI
from .geometry import TARGET as SCI_OLD
from .queue_sklearn import EXTRA, PANEL, SOURCE, TARGET, job, main
from .replica import METHODS as CONTROLS

SCI_NEW = {**SCI_OLD, "scipy": "1.17.0"}
QUEUES = ("fifo", "novelty", "family")
METHODS = [*CONTROLS, "pool", *QUEUES]
TRANSFER = [*CONTROLS, *QUEUES]
GROUPED = {"pool": EXTRA["pool"]}


if __name__ == "__main__":
    scipy = sys.argv[1] == "scipy"
    if sys.argv[1] not in ("sklearn", "scipy"):
        raise ValueError("Expected sklearn or scipy")
    main(
        Path(sys.argv[2]),
        panel=SCI if scipy else PANEL,
        methods=TRANSFER if scipy else METHODS,
        seed=2076 if scipy else 2075,
        job=job,
        old=SCI_OLD if scipy else SOURCE,
        new=SCI_NEW if scipy else TARGET,
    )
