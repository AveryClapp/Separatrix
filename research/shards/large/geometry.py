"""D47. Transfer D46 intact to new SciPy components."""

import sys
from pathlib import Path

from .forward import SOURCE, TARGET
from .joint import METHODS as ORIGINAL
from .joint import job, main
from .run import GEOMETRY_PANEL as PANEL

METHODS = [m for m in ORIGINAL if m != "joint_one"] + ["joint_one"]

if __name__ == "__main__":
    main(
        Path(sys.argv[1]),
        panel=PANEL,
        methods=METHODS,
        seed=2072,
        job=job,
        old=SOURCE,
        new=TARGET,
    )
