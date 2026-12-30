"""D39. Test a one-item slowdown budget on the first observation only."""

import sys
from functools import partial
from pathlib import Path

from .replica import METHODS as CONTROLS
from .replica import routed_trial, run_job, selective
from .run import SHOCK_PANEL as PANEL
from .sklearn_transfer import main


def single(source, *, stress=False):
    return selective(
        {"ids": source["ids"], "samples": source["samples"][:1]}, stress=stress
    )


ROUTERS = {"single": single, "shock": partial(single, stress=True)}
METHODS = [*CONTROLS, *ROUTERS]


def job(base, source, ref, method, panel):
    if method in ROUTERS:
        return routed_trial(
            base, source, ref, "static", panel=panel, router=ROUTERS[method]
        )
    return run_job(base, source, ref, method, panel)


if __name__ == "__main__":
    main(Path(sys.argv[1]), panel=PANEL, methods=METHODS, seed=2064, job=job)
