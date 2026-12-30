"""D126–127. Enable private collection writes after shared startup."""

import sys

import pytest

from .plugin import data


@pytest.hookimpl(tryfirst=True)
def pytest_sessionstart():
    data["startup_writer"] = not sys.dont_write_bytecode
    sys.dont_write_bytecode = False
