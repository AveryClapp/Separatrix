"""D124. Compare pandas rounding with a deterministic integer oracle."""

import json
import sys
from importlib.metadata import version
from pathlib import Path

from .forward_report import HERE

LIMIT = 2**63 - 1
UNITS = {
    "us": 1000,
    "ms": 10**6,
    "s": 10**9,
    "min": 60 * 10**9,
    "h": 3600 * 10**9,
    "D": 86400 * 10**9,
}
VERSIONS = ("2.3.2", "2.3.3")


def nearest(value, step):
    q, r = divmod(value, step)
    if 2 * r > step or (2 * r == step and q % 2):
        q += 1
    result = q * step
    return result if abs(result) <= LIMIT else None


def cases():
    for unit, step in UNITS.items():
        for edge in (-LIMIT, LIMIT):
            midpoint = edge // step * step + step // 2
            for delta in (-1, 0, 1):
                value = midpoint + delta
                if abs(value) <= LIMIT:
                    yield unit, value, delta


def observe():
    import pytest
    from pandas import Timestamp
    from pandas.errors import OutOfBoundsDatetime
    from pandas.tests.scalar.timestamp.methods.test_round import TestTimestampRound

    packages = {p: version(p) for p in ("pandas", "numpy", "hypothesis", "pytest")}
    test = TestTimestampRound()
    body = test.test_round_sanity.hypothesis.inner_test
    rows = []
    for unit, value, delta in cases():
        try:
            actual = Timestamp(value).round(unit).value
        except OutOfBoundsDatetime:
            actual = None
        try:
            body(test, value, Timestamp.round)
            outcome = "pass"
        except OutOfBoundsDatetime:
            outcome = "unexpected overflow"
        except pytest.fail.Exception as err:
            if "DID NOT RAISE" not in str(err) or "OutOfBoundsDatetime" not in str(err):
                raise
            outcome = "expected overflow"
        rows.append([unit, value, delta, actual, outcome])
    return {"packages": packages, "rows": rows}


def verify(data):
    if len(data) != len(VERSIONS):
        raise ValueError("Missing release")
    for release, run in zip(VERSIONS, data):
        if run["packages"] != {
            "pandas": release,
            "numpy": "2.3.1",
            "hypothesis": "6.131.9",
            "pytest": "8.3.5",
        }:
            raise ValueError("Version drift")
        if [tuple(row[:3]) for row in run["rows"]] != list(cases()):
            raise ValueError("Boundary inputs changed")
        for unit, value, _, actual, outcome in run["rows"]:
            if actual != nearest(value, UNITS[unit]):
                raise ValueError("Rounding disagrees with integer oracle")
            if outcome not in ("pass", "unexpected overflow", "expected overflow"):
                raise ValueError("Invalid property result")


def render(data):
    verify(data)
    print("# D124 · timestamp rounding near representable limits")
    print("""
Run the installed pandas test body with explicit integer inputs,
without the Hypothesis generator. The property checks multiple
units for each input. Independently call Timestamp.round for the
listed unit and compare with nearest-even integer arithmetic.
An overflow is correct when that integer is outside the timestamp
range. Only failing property inputs appear below.
""")
    for release, run in zip(VERSIONS, data):
        failures = sum(row[-1] != "pass" for row in run["rows"])
        print(
            f"* pandas {release} matched nearest-even on {len(run['rows'])} inputs. The test body failed on {failures}."
        )
    print("""
| Release | Unit | Input ns | Offset ns | Actual ns | Test body |
|:--|:--|--:|--:|--:|:--|""")
    for release, run in zip(VERSIONS, data):
        for unit, value, delta, actual, outcome in run["rows"]:
            if outcome != "pass":
                print(
                    f"| {release} | {unit} | {value} | {delta} | {actual if actual is not None else 'overflow'} | {outcome} |"
                )


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with Path(sys.argv[1]).open("x") as f:
            json.dump(observe(), f)
    else:
        render(json.loads((HERE / "rounding.json").read_bytes()))
