"""D68–69. Compare sequential CI steps with one pooled three-worker job."""

import json
import sys
from importlib.metadata import version
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from . import (
    cold_stripe,
    manifest_report,
    pilot,
    registry,
    residual_report,
    scout,
    slack_report,
    slope,
    stream,
    stripe,
)
from .crossing import exhaustive_step_search, improve
from .frame import ROOT, TARGET, execute, rebuild
from .residual import SCI_NEW, job, route, routed_trial
from .run import (
    ARITHMETIC_PANEL,
    ARRAY_PANEL,
    COMBINED_PANEL,
    CONTAINER_PANEL,
    CONVERSION_PANEL,
    EXTENSION_PANEL,
    LARGE_PANEL,
    MATRICES_PANEL,
    PANDAS_COMBINED_PANEL,
    PILOT_PANEL,
    SCOUT_PANEL,
    SIGNAL_PANEL,
    STRESS_PANEL,
    STRIPE_PANEL,
    TIME_PANEL,
    TRANSFER_PANEL,
    WINDOW_PANEL,
)

STUDIES = {
    "scipy": (
        SCI_NEW,
        2093,
        [SIGNAL_PANEL, MATRICES_PANEL, COMBINED_PANEL],
        residual_report,
        ("signal", "matrices"),
    ),
    "pandas": (
        {**TARGET, "python-dateutil": "2.9.0.post0"},
        2094,
        [ARRAY_PANEL, WINDOW_PANEL, PANDAS_COMBINED_PANEL],
        slack_report,
        ("array", "window"),
    ),
}
METHODS = [
    "split_cyclic",
    "split_median",
    "split_lpt_one",
    "cyclic",
    "median",
    "lpt_one",
    "lpt",
    "fixed",
    "refine",
]


def study(project):
    if project in scout.STUDIES:
        parent, seed = scout.STUDIES[project]
        if parent:
            target, _, panels, report, names, _ = study(parent)
            return target, seed, panels, report, names, scout.METHODS
        return (
            STUDIES["pandas"][0],
            seed,
            [ARRAY_PANEL, ARITHMETIC_PANEL, SCOUT_PANEL],
            slack_report,
            ("array", "arithmetic"),
            scout.METHODS,
        )
    if project in pilot.STUDIES:
        parent, seed = pilot.STUDIES[project]
        if parent:
            target, _, panels, report, names, _ = study(parent)
            return target, seed, panels, report, names, pilot.METHODS
        if project == "pilot_stress":
            return (
                STUDIES["pandas"][0],
                seed,
                [ARITHMETIC_PANEL, CONVERSION_PANEL, STRESS_PANEL],
                slack_report,
                ("arithmetic", "conversion"),
                ["median", "adaptive", "eager", "pilot"],
            )
        return (
            STUDIES["pandas"][0],
            seed,
            [ARRAY_PANEL, CONVERSION_PANEL, PILOT_PANEL],
            slack_report,
            ("array", "conversion"),
            pilot.METHODS,
        )
    if project == "flow":
        target, _, panels, report, names = STUDIES["scipy"]
        return (
            target,
            2106,
            panels,
            report,
            names,
            [
                "cyclic",
                "bytes",
                "median",
                "lpt_one",
                "delta",
                "adaptive",
                *stream.BYTE_POLICIES,
            ],
        )
    if project in ("stream", "giant"):
        target, _, panels, report, names, _ = study(
            "transfer" if project == "stream" else "stripe"
        )
        return (
            target,
            2104 if project == "stream" else 2105,
            panels,
            report,
            names,
            stream.METHODS,
        )
    if project == "transfer":
        return (
            STUDIES["pandas"][0],
            2103,
            [CONVERSION_PANEL, WINDOW_PANEL, TRANSFER_PANEL],
            slack_report,
            ("conversion", "window"),
            ["cyclic", "bytes", "median", "lpt_one", "adaptive", *cold_stripe.COLD],
        )
    if project == "cold_stripe":
        target, _, panels, report, names, _ = study("stripe")
        return target, 2102, panels, report, names, cold_stripe.METHODS
    if project == "stripe":
        return (
            STUDIES["pandas"][0],
            2101,
            [ARITHMETIC_PANEL, TIME_PANEL, STRIPE_PANEL],
            slack_report,
            ("arithmetic", "time"),
            stripe.METHODS,
        )
    if project == "registry":
        target, _, panels, report, names, _ = study("large")
        return (
            target,
            2100,
            panels,
            report,
            names,
            ["median", "lpt_one", "robust", "bound"],
        )
    if project in ("slope", "large"):
        target, _, panels, report, names = STUDIES["pandas"]
        if project == "large":
            return (
                target,
                2098,
                [EXTENSION_PANEL, CONTAINER_PANEL, LARGE_PANEL],
                manifest_report,
                ("extension", "containers"),
                slope.METHODS,
            )
        return target, 2097, panels, report, names, slope.METHODS
    if project == "delta":
        target, _, panels, report, names = STUDIES["pandas"]
        return target, 2096, panels, report, names, ["lpt_one", "original", "delta"]
    return (*STUDIES[project], METHODS)


def policy(method):
    if method in ("original", "delta"):
        return "refine", exhaustive_step_search if method == "original" else improve
    # D68–69 predate incremental scoring.
    return method.removeprefix("split_"), exhaustive_step_search


def histories(project):
    _, _, _, report, names, _ = study(project)
    pairs = [report.archive(p) for p in names]
    sources = [rebuild(p["source"], include_phases=True) for p in pairs]
    a, b = sources
    joined = {k: a[k] + b[k] for k in ("ids", "phase_us")}
    joined["samples"] = [
        {"us": x["us"] + y["us"]} for x, y in zip(a["samples"], b["samples"])
    ]
    return pairs, [*sources, joined]


def fixed(sources):
    return {**route(sources[0], "lpt_one"), **route(sources[1], "lpt_one")}


def references(pairs, project):
    refs = [{k: p["target"][k] for k in ("ids", "outcomes")} for p in pairs]
    union = {k: refs[0][k] + refs[1][k] for k in refs[0]}
    if project in ("large", "registry"):
        name = "tests/frame/indexing/test_setitem.py::TestDataFrameSetItem::test_setitem_with_ea_name"
        position = union["ids"].index(name + "[datetime64[ns, UTC]]")
        if name + "[decimal]" in union["ids"]:
            raise ValueError("Decimal parameter already collected")
        union["ids"].insert(position, name + "[decimal]")
        union["outcomes"].insert(
            position,
            [[phase, "passed", False] for phase in ("setup", "call", "teardown")],
        )
    return [*refs, union]


def measure(base, project):
    target, seed, panels, _, _, methods = study(project)
    packages = {p: version(p) for p in target}
    if packages != target:
        raise ValueError("Target drift")
    start = clock()
    pairs, sources = histories(project)
    load = clock() - start
    refs = references(pairs, project)
    diagnostic = {}
    if project == "registry":
        files = registry.subset(panels[2], route(sources[2], "lpt_one"))
        start = clock()
        observed = execute(base, panels[2], collect=True, files_subset=files)
        diagnostic = {"ids": observed, "wall_ns": clock() - start}
        registry.check_missing(refs[2]["ids"], files, observed)
    oracles = [execute(base, panel) for panel in panels]
    if any(run[k] != ref[k] for run, ref in zip(oracles, refs) for k in ref):
        raise ValueError("Serial reference drift")
    rng = Random(seed)
    rows = []
    for i in range(7):
        order = methods.copy()
        rng.shuffle(order)
        row = {}
        for method in order:
            start = clock()
            if method in stream.POLICIES:
                jobs = [stream.trial(base, refs[2], method, panels[2])]
            elif method in cold_stripe.COLD:
                jobs = [cold_stripe.job(base, refs[2], method, panels[2])]
            elif method in stripe.WIDTHS:
                jobs = [
                    routed_trial(
                        base,
                        None,
                        refs[2],
                        "static",
                        panel=panels[2],
                        router=lambda _, method=method: stripe.placement(
                            sources[2], [p["source"]["jobs"][0] for p in pairs], method
                        ),
                    )
                ]
            elif method == "bound":
                jobs = [
                    routed_trial(
                        base,
                        sources[2],
                        refs[2],
                        "static",
                        panel=panels[2],
                        router=registry.bound,
                        natural_registration=True,
                    )
                ]
            elif method in slope.POLICIES:
                jobs = [
                    slope.trial(base, pairs, sources[2], refs[2], method, panels[2])
                ]
            elif method == "fixed":
                jobs = [
                    routed_trial(
                        base,
                        None,
                        refs[2],
                        "static",
                        panel=panels[2],
                        router=lambda _: fixed(sources),
                    )
                ]
            else:
                parts = (0, 1) if method.startswith("split_") else (2,)
                name, search = policy(method)
                jobs = [
                    job(
                        base,
                        sources[j],
                        refs[j],
                        name,
                        panels[j],
                        search=search,
                    )
                    for j in parts
                ]
            row[method] = {"wall_ns": clock() - start, "jobs": jobs}
        if (
            project == "delta"
            and row["original"]["jobs"][0]["routes"]
            != row["delta"]["jobs"][0]["routes"]
        ):
            raise ValueError("Placement drift")
        rows.append(row)
        print(i, flush=True)
    return {
        "diagnostic": diagnostic,
        "packages": packages,
        "oracles": oracles,
        "load_ns": load,
        "rows": rows,
    }


if __name__ == "__main__":
    project = sys.argv[1]
    path = Path(sys.argv[2])
    if path.exists():
        raise FileExistsError(path)
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        data = measure(Path(tmp), project)
    with path.open("x") as out:
        json.dump(data, out, separators=(",", ":"))
