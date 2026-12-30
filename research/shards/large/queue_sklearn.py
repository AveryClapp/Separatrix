"""D49. Transfer D48 unchanged to a new scikit-learn release."""

import sys
from pathlib import Path

from .pool import PANEL, ROUTERS
from .pool import TARGET as PRIOR
from .pool import job as grouped
from .queue_trial import METHODS as PREVIOUS
from .queue_trial import job as queue_job
from .queue_trial import main

SOURCE = {**PRIOR, "narwhals": "2.31.0"}
TARGET = {**SOURCE, "scikit-learn": "1.9.0"}
EXTRA = {m: ROUTERS[m] for m in ("robust", "pool")}
METHODS = [
    *PREVIOUS[: PREVIOUS.index("fifo")],
    *EXTRA,
    *PREVIOUS[PREVIOUS.index("fifo") :],
]


def job(base, source, ref, method, panel):
    run = grouped if method in EXTRA else queue_job
    return run(base, source, ref, method, panel)


if __name__ == "__main__":
    main(
        Path(sys.argv[1]),
        panel=PANEL,
        methods=METHODS,
        seed=2074,
        job=job,
        old=SOURCE,
        new=TARGET,
    )
