"""Preserve the upstream selection and record each selected test phase."""

import json
import os
from pathlib import Path

import pytest

path = Path(os.environ["D22_REPORT"])
data = {"ids": [], "reports": []}


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(items):
    data["ids"] = [t.nodeid for t in items]
    order = json.loads(path.read_text())
    if order is not None:
        items[:] = [items[i] for i in order]


def pytest_runtest_logreport(report):
    data["reports"].append(
        [
            report.nodeid,
            report.when,
            report.outcome,
            hasattr(report, "wasxfail"),
            round(report.duration * 1e6),
        ]
    )


def pytest_sessionfinish():
    path.write_text(json.dumps(data))
