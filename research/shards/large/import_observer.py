"""Record modules loaded before collection and when execution ends."""

import sys

import pytest

from .plugin import data


def snapshot():
    paths = set()
    for module in tuple(sys.modules.values()):
        # Bypass lazy module attributes. Do not import anything for the snapshot.
        if isinstance(module, type(sys)):
            cache = object.__getattribute__(module, "__dict__").get("__cached__")
            if isinstance(cache, str) and cache.startswith(sys.pycache_prefix + "/"):
                paths.add(cache)
    return sorted(paths)


@pytest.hookimpl(tryfirst=True)
def pytest_sessionstart():
    data["at_start"] = snapshot()


@pytest.hookimpl(tryfirst=True)
def pytest_sessionfinish():
    data["at_finish"] = snapshot()
