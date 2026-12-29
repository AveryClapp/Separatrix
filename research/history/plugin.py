"""One pytest process per replay. Keep traces off the measured failing revision."""
import json
import os
from pathlib import Path
import sys
from time import perf_counter_ns as clock

import pytest

MODE = os.environ["D3_MODE"]
MODULE = str(Path(os.environ["D3_MODULE"]).resolve())
RESULT = {"failures": [], "invalid": [], "durations": [], "traces": [], "order_ns": 0}
TRACE = []


def trace(frame, event, arg):
    if frame.f_code.co_filename != MODULE:
        return None
    if event == "line":
        TRACE.append((frame.f_code.co_qualname, frame.f_lineno))
    return trace


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(items):
    items[:] = [i for i in items if not i.get_closest_marker("xfail")
                and not getattr(i.obj, "is_hypothesis_test", False)]
    RESULT["ids"] = [i.nodeid for i in items]
    if MODE == "time":
        start = clock()
        from research.history.order import prioritize
        order = prioritize(os.environ["D3_POLICY"], int(os.environ["D3_SEED"]),
                           len(items), Path(os.environ["D3_CACHE"]))
        items[:] = [items[i] for i in order]
        RESULT["order_ns"] = clock() - start
        RESULT["order"] = order


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    RESULT.setdefault("loop_start", clock())


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    if MODE != "trace":
        yield
        return
    TRACE.clear()
    old = sys.gettrace()
    sys.settrace(trace)
    try:
        yield
    finally:
        sys.settrace(old)
    RESULT["traces"].append(TRACE.copy())


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_logreport(report):
    if report.skipped or (report.failed and report.when != "call"):
        RESULT["invalid"].append(report.nodeid)
    if report.when == "call":
        if report.failed:
            RESULT.setdefault("first", clock())
            RESULT["failures"].append(report.nodeid)
        RESULT["durations"].append(report.duration)


def pytest_sessionfinish(session, exitstatus):
    imported = {getattr(m, "__file__", None) for m in list(sys.modules.values())}
    if MODULE not in imported:
        RESULT["invalid"].append("Incorrect module resolution")
    Path(os.environ["D3_RESULT"]).write_text(json.dumps(RESULT))
