"""Capture full per-item protocol duration only on D23 source profiles."""

from time import perf_counter_ns

import pytest

from .plugin import data


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_protocol(item):
    start = perf_counter_ns()
    result = yield
    data.setdefault("protocol", []).append(
        [item.nodeid, round((perf_counter_ns() - start) / 1000)]
    )
    return result
