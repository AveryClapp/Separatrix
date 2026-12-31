"""D129–177. Pair each source scout with fresh released-wheel targets."""

import json
import subprocess
import sys
import sysconfig
from contextlib import contextmanager
from importlib.metadata import version
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from . import bytecode_study as study
from . import (
    capture_guard,
    chain,
    exposure,
    import_cache,
    junit_check,
    learn,
    live,
    prefetch,
    stream,
)
from .datetime_reference import OLD
from .run import ROOT, execute

ENVS = {
    "index": "series-2.3.2",
    "graph": "nx-3.4.2",
    "numerical": "family-1.16.0",
    "mixed": "series-2.3.2",
    "pooled": "series-2.3.2",
}
BACKGROUND_STUDIES = ("quorum", "timely", "regret")
ARMS = ["median_full", "live_none", "live_full", "live_large", "live_shared"]


COST_ARMS = [*ARMS[:-1], "live_bound", "live_threaded", "live_bounded"]


BOX_ARMS = ["median_full", "live_full", "single_full", "box_full"]


def design(
    project,
    cost,
    box=False,
    rates=False,
    intact=False,
    grouped=False,
    overlap=False,
    instrument=None,
):
    if instrument:
        if cost or box or rates or intact or grouped or overlap:
            raise ValueError("Conflicting experiments")
        if instrument == "regret":
            number = 174 + ("index", "graph", "numerical", "mixed").index(project)
            policy = "live" if project == "index" else "elastic"
            arms = [
                "median_regret",
                *(policy + "_" + r for r in ("full", "point", "merge", "regret")),
            ]
            if project != "index":
                arms.append("single_regret")
            return number, 10000 + number, arms
        if instrument == "timely":
            number = 172 + ("index", "graph").index(project)
            policy = "live" if project == "index" else "elastic"
            return (
                number,
                10000 + number,
                [
                    "median_robust",
                    *(
                        policy + "_" + r
                        for r in ("full", "quorum", "merge", "point", "robust")
                    ),
                ],
            )
        if instrument == "quorum":
            number = 168 + ("index", "graph", "numerical", "pooled").index(project)
            policy = "live" if project == "index" else "elastic"
            arms = [
                "median_quorum",
                *(policy + "_" + r for r in ("full", "early", *prefetch.TAILS)),
            ]
            if project != "index":
                arms.append("single_quorum")
            return number, 10000 + number, arms
        if instrument == "elastic":
            number = 162 + ("pooled", "mixed", "graph", "numerical").index(project)
            return (
                number,
                10000 + number,
                ["median_stock", "single_stock", "release_stock", "elastic_stock"],
            )
        if instrument == "anchor" and project == "mixed":
            return (
                158,
                10158,
                ["median_stock", "single_stock", "front_stock", "anchor_stock"],
            )
        if instrument == "junit":
            number = 153 + ("index", "mixed", "pooled").index(project)
            variant = "fused"
        elif instrument == "capture":
            number = 148 + ("index", "mixed", "graph", "pooled", "numerical").index(
                project
            )
            variant = "guard"
        else:
            raise ValueError("Invalid study")
        live_policy = "live" if project == "index" else "single"
        return (
            number,
            10000 + number,
            [
                f"{policy}_{mode}"
                for policy in ("median", live_policy)
                for mode in ("stock", variant)
            ],
        )
    if overlap:
        if cost or box or rates or intact or grouped:
            raise ValueError("Conflicting experiments")
        i = ("index", "graph").index(project)
        policy = "live" if project == "index" else "single"
        return (
            145 + i,
            9115 + i,
            [
                "median_early",
                *(policy + "_" + r for r in ("full", "compact", "lexical", "early")),
            ],
        )
    if grouped:
        if cost or box or rates or intact:
            raise ValueError("Conflicting experiments")
        i = ("index", "graph", "numerical", "mixed").index(project)
        policy = "live" if project == "index" else "single"
        rules = ["full", "directory", "bound", "compact"]
        if project != "mixed":
            rules.extend(("large", "none"))
        return (
            141 + i,
            9111 + i,
            ["median_directory", *(policy + "_" + rule for rule in rules)],
        )
    if intact:
        if rates or cost or box or project != "numerical":
            raise ValueError("Invalid split ablation")
        return 140, 8116, ["median_full", "single_full", "box_full", "intact_full"]
    if rates:
        if cost or box or project != "index":
            raise ValueError("Invalid exposure experiment")
        return (
            139,
            8115,
            ["median_full", "live_full", *(m + "_full" for m in exposure.METHODS)],
        )
    if box:
        if cost:
            raise ValueError("Conflicting experiments")
        offset = ("mixed", "graph", "numerical", "pooled").index(project)
        return 135 + offset, 8111 + offset, BOX_ARMS
    if project == "pooled":
        raise ValueError("Pooled requires the box experiment")
    if cost:
        offset = ("graph", "numerical").index(project)
        return 133 + offset, 7112 + offset, COST_ARMS
    offset = list(ENVS).index(project)
    return 129 + offset, 6111 + offset, ARMS


def require(expected):
    if (
        sys.version_info[:3] != (3, 12, 16)
        or sys.implementation.name != "cpython"
        or sys.flags.optimize
        or any(version(p) != v for p, v in expected.items())
    ):
        raise ValueError("Environment drift")


def source(base, project):
    panel, old, _, _ = live.STUDIES[project]
    expected = OLD if project == "index" else old
    require(expected)
    ref = json.loads((base / "reference.json").read_bytes())
    stable = project == "mixed"
    prefix = base / "cache"
    prefix.mkdir()
    start = clock()
    job = stream.trial(
        base,
        ref,
        "scout",
        panel,
        protocol=True,
        bytecode=("observe", prefix),
        stable_examples=stable,
    )
    summary = learn.summary(ref["ids"], panel, job)
    if "--exposure" in sys.argv:
        summary = exposure.summary(ref["ids"], summary)
    (base / "live.json").write_bytes(learn.encode(summary))
    recorded = clock()
    site = Path(sysconfig.get_path("platlib"))
    entries = import_cache.catalog(prefix, site, job)
    (base / "manifest.json").write_bytes(learn.encode(entries))
    if "--prefetch" in sys.argv:
        order = prefetch.order(entries, prefix, site)
        (base / "order.json").write_bytes(learn.encode(order))
    cataloged = clock()
    if sys.argv[-1] == "--serial":
        oracle = execute(base, panel, reference=ref, stable_examples=stable)
    else:
        oracle = None
    result = {
        "job": job,
        "record_ns": recorded - start,
        "catalog_ns": cataloged - recorded,
        "site": str(site),
        "oracle": oracle,
        "packages": expected,
    }
    if "--prefetch" in sys.argv:
        result["order"] = order
    (base / "observed.json").write_bytes(learn.encode(result))


@contextmanager
def failure_context(path, base, block):
    """Keep worker histories on a failed block, without logs or output bodies."""
    state = {"block": block, "arm": "source"}
    try:
        yield state
    except Exception:
        try:
            evidence = {}
            for f in Path(base).rglob("report-*.json"):
                raw = json.loads(f.read_bytes())
                if isinstance(raw, dict) and raw.get("reports"):
                    evidence[str(f.relative_to(base))] = {
                        k: raw[k]
                        for k in (
                            "ids",
                            "reports",
                            "properties",
                            "claims",
                            "shards",
                            "collect_ns",
                        )
                        if k in raw
                    }
            if evidence:
                with path.with_suffix(".failure.json").open("xb") as out:
                    out.write(learn.encode({**state, "workers": evidence}))
        except (OSError, ValueError) as exc:
            print(
                f"Could not persist worker histories ({type(exc).__name__})",
                file=sys.stderr,
            )
        raise


def measure(
    base,
    project,
    path,
    *,
    cost=False,
    box=False,
    rates=False,
    intact=False,
    grouped=False,
    overlap=False,
    instrument=None,
):
    _, seed, arms = design(
        project, cost, box, rates, intact, grouped, overlap, instrument
    )
    panel = live.STUDIES[project][0]
    data, expected = study.inputs(project)
    require(expected)
    ref = chain.reference(data)
    feedback = project == "index"
    start = clock()
    oracle = execute(
        base,
        panel,
        reference=ref,
        feedback_start=start if feedback else None,
        stable_examples=project == "mixed",
    )
    elapsed = clock() - start
    vectors = study.profiles(data, project)
    start = clock()
    (base / "median.json").write_bytes(learn.encode(vectors))
    write = clock() - start
    result = {
        "oracle": oracle,
        "oracle_ns": elapsed,
        "write_ns": write,
        "packages": expected,
        "rows": [],
    }
    rng = Random(seed)
    source_ref = {k: data["source"][k] for k in ("ids", "outcomes")}
    (base / "reference.json").write_bytes(learn.encode(source_ref))
    for i in range(7):
        with (
            TemporaryDirectory(dir=base) as tmp,
            failure_context(path, tmp, i) as state,
        ):
            folder = Path(tmp)
            (folder / "reference.json").hardlink_to(base / "reference.json")
            (folder / "median.json").hardlink_to(base / "median.json")
            cmd = [
                ROOT / "build" / ENVS[project] / "bin/python",
                "-B",
                "-m",
                __spec__.name,
                project,
                folder,
                "--source",
            ]
            if overlap or instrument in BACKGROUND_STUDIES:
                cmd.append("--prefetch")
            if rates:
                cmd.append("--exposure")
            if i == 0:
                cmd.append("--serial")
            subprocess.run(cmd, check=True, cwd=ROOT)
            observed = json.loads((folder / "observed.json").read_bytes())
            old_site = Path(observed.pop("site"))
            entries = json.loads((folder / "manifest.json").read_bytes())
            order = arms.copy()
            rng.shuffle(order)
            row = {}
            for arm in order:
                state["arm"] = arm
                policy, rule = arm.split("_")
                with TemporaryDirectory(dir=folder) as tmp2:
                    prefix = Path(tmp2)
                    if rule in prefetch.BACKGROUND:
                        row[arm] = prefetch.trial(
                            folder,
                            panel,
                            ref,
                            feedback,
                            policy,
                            rule,
                            prefix,
                            old_site,
                            notify=feedback and instrument in BACKGROUND_STUDIES,
                        )
                        continue
                    start = clock()
                    linked = []
                    if rule != "none":
                        manifest = json.loads((folder / "manifest.json").read_bytes())
                        linked = import_cache.restore(
                            manifest,
                            "compact"
                            if instrument and instrument not in BACKGROUND_STUDIES
                            else rule,
                            old_site,
                            folder / "cache",
                            prefix,
                        )
                    restore = clock() - start if rule != "none" else 0
                    run = study.job(
                        folder,
                        panel,
                        ref,
                        feedback,
                        policy,
                        (
                            "switch",
                            prefix,
                            "xml" + rule if instrument == "junit" else rule,
                        )
                        if instrument in ("capture", "junit")
                        else ("switch", prefix),
                        notify=feedback and instrument in BACKGROUND_STUDIES,
                    )
                    row[arm] = {**run, "linked": linked, "restore_ns": restore}
            if instrument == "junit":
                junit_check.audit(row, ref["outcomes"])
            elif instrument == "capture":
                capture_guard.audit(row, ref["ids"])
            result["rows"].append(
                {"observed": observed, "entries": entries, "targets": row}
            )
            temp = path.with_name(path.name + ".partial")
            temp.write_bytes(learn.encode(result))
            print(i, flush=True)
    temp.rename(path)


if __name__ == "__main__":
    name = sys.argv[1]
    path = Path(sys.argv[2])
    if "--source" in sys.argv:
        source(path, name)
    else:
        if path.exists() or path.with_name(path.name + ".partial").exists():
            raise FileExistsError(path)
        with TemporaryDirectory(dir=ROOT / "build") as tmp:
            measure(
                Path(tmp),
                name,
                path,
                cost="--cost" in sys.argv,
                box="--box" in sys.argv,
                rates="--exposure" in sys.argv,
                intact="--intact" in sys.argv,
                grouped="--directory" in sys.argv,
                overlap="--prefetch" in sys.argv,
                instrument="regret"
                if "--regret" in sys.argv
                else "timely"
                if "--timely" in sys.argv
                else "quorum"
                if "--quorum" in sys.argv
                else "elastic"
                if "--elastic" in sys.argv
                else "anchor"
                if "--anchor" in sys.argv
                else "junit"
                if "--junit" in sys.argv
                else "capture"
                if "--capture-study" in sys.argv
                else None,
            )
