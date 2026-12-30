"""D125. Fix Hypothesis generation without changing test selection."""

import pytest
from hypothesis import settings

from .plugin import data


@pytest.hookimpl(trylast=True)
def pytest_configure():
    settings.register_profile(
        "d125", parent=settings.default, derandomize=True, database=None
    )
    settings.load_profile("d125")
    data["properties"] = []


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    obj = getattr(item, "obj", None)
    if getattr(obj, "is_hypothesis_test", False):
        config = obj._hypothesis_internal_use_settings
        if not config.derandomize or config.database is not None:
            raise RuntimeError(f"Unpinned property {item.nodeid}")
        data["properties"].append(item.nodeid)


def pytest_runtest_logreport(report):
    if report.failed:
        data.setdefault("diagnostics", []).append(
            [report.nodeid, report.when, report.longreprtext]
        )
