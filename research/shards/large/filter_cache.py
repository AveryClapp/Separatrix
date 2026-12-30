"""One-entry warning filter transformation cache for pinned research workers."""

import sys
import warnings


def memoize(apply, counts):
    previous = None
    output = None

    def cached(config_filters, cmdline_filters):
        nonlocal previous, output
        key = (tuple(warnings.filters), tuple(config_filters), tuple(cmdline_filters))
        if key == previous:
            warnings.filters[:] = output
            warnings._filters_mutated()
            counts[0] += 1
        else:
            apply(config_filters, cmdline_filters)
            previous = key
            output = tuple(warnings.filters)
            counts[1] += 1

    return cached


def audit_counts(job, enabled):
    for run in job["runs"]:
        if not enabled:
            if "filter_counts" in run:
                raise ValueError("Cached control")
            continue
        counts = run.get("filter_counts")
        if (
            not isinstance(counts, list)
            or len(counts) != 2
            or any(type(v) is not int or v < 0 for v in counts)
            or counts[1] < 1
            or sum(counts) < len(run["us"])
        ):
            raise ValueError("Invalid filter counts")


def pytest_sessionstart(session):
    import _pytest.warnings as hooks
    import pytest

    from .plugin import data

    if (
        sys.implementation.name != "cpython"
        or sys.version_info[:2] != (3, 12)
        or pytest.__version__ != "8.3.5"
    ):
        raise RuntimeError("Unsupported filter experiment environment")
    original = hooks.apply_warning_filters
    data["filter_counts"] = [0, 0]
    hooks.apply_warning_filters = memoize(original, data["filter_counts"])
    session.config.add_cleanup(
        lambda: setattr(hooks, "apply_warning_filters", original)
    )
