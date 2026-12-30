"""D44R. Restore the full suite's masked-records import on every worker."""

from importlib import import_module


def pytest_configure():
    import_module("numpy.ma.mrecords")
