"""D44. Validate the D43R blend on a new project panel."""

import sys
from pathlib import Path

from .entropy import METHODS as PREVIOUS
from .entropy import job
from .replica import SOURCE, TARGET
from .run import COLD_NUMPY_PANEL as PANEL
from .sklearn_transfer import main

METHODS = [*PREVIOUS[:-2], "minimax", "blend"]

if __name__ == "__main__":
    main(
        Path(sys.argv[1]),
        panel=PANEL,
        methods=METHODS,
        seed=2069,
        job=job,
        old=SOURCE,
        new=TARGET,
    )
