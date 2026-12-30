"""Audit D44 transfer without using target durations to schedule."""

import gzip
import json
import sys
from pathlib import Path

from .cold_numpy import METHODS, PANEL, SOURCE, TARGET
from .entropy_report import COLD, HERE, diagnostics, read, render_table, verify


def archive():
    with gzip.open(HERE / "cold_numpy.json.gz", "rt") as f:
        return json.load(f)


def render(data):
    values = verify(
        data, panel=PANEL, old=SOURCE, new=TARGET, seed=2069, methods=METHODS
    )
    render_table(
        data, "D44R · NumPy cold placement transfer", methods=METHODS, unprofiled=COLD
    )
    diagnostics(data, values)


if __name__ == "__main__":
    render(read(Path(sys.argv[1])) if len(sys.argv) > 1 else archive())
