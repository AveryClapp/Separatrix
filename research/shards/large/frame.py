"""D34. Reconstruct timing history from parallel pandas file assignments."""

import json
import sys
from importlib.metadata import version
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from .run import FRAME_PANEL as PANEL
from .run import ROOT, execute
from .series import SOURCE, TARGET, trial

METHODS = ["cyclic", "bytes", "median", "one", "point", "protocol_beam"]


def rebuild(prior, *, include_phases=False):
    """Recover each full protocol timing vector in original collection order."""
    ids = prior["ids"]
    samples = []
    phases = [None] * len(ids) if include_phases else None
    for job in prior["jobs"]:
        times = [None] * len(ids)
        if len(job["runs"]) != 3 or len(job["shards"]) != 3:
            raise ValueError("Missing worker")
        for shard, run in zip(job["shards"], job["runs"]):
            if len(shard) != len(run["protocol_us"]) or len(shard) != len(run["us"]):
                raise ValueError("Incomplete protocol timings")
            for i, t, u in zip(shard, run["protocol_us"], run["us"]):
                if (
                    not 0 <= i < len(ids)
                    or times[i] is not None
                    or t + 2 < u
                    or min(t, u) < 0
                ):
                    raise ValueError("Invalid history")
                times[i] = t
                if phases is not None and not samples:
                    phases[i] = u
        if None in times:
            raise ValueError("Missing item")
        samples.append({"us": times})
    if len(samples) != 3:
        raise ValueError("Missing job")
    result = {"ids": ids, "samples": samples}
    if phases is not None:
        result["phase_us"] = phases
    return result


def measure(
    base,
    source_path,
    *,
    panel=PANEL,
    methods=METHODS,
    seed=2059,
    run_job=None,
    include_phases=False,
):
    start = clock()
    oracle = execute(base, panel)
    elapsed = clock() - start
    ref = {"ids": oracle.pop("ids"), "outcomes": oracle.pop("outcomes")}
    print(len(ref["ids"]), elapsed / 1e9, flush=True)
    result = {**ref, "oracle": oracle, "oracle_ns": elapsed}
    if source_path is None:
        result["jobs"] = [
            trial(base, None, ref, "bytes", panel, protocol=True) for _ in range(3)
        ]
        return result
    start = clock()
    prior = json.loads(source_path.read_text())
    loaded = clock()
    profiles = rebuild(prior, include_phases=include_phases)
    one = {"ids": profiles["ids"], "samples": profiles["samples"][:1]}
    result.update(load_ns=loaded - start, rebuild_ns=clock() - loaded, rows=[])
    rng = Random(seed)
    for i in range(7):
        order = methods.copy()
        rng.shuffle(order)
        row = {}
        for m in order:
            if run_job is not None:
                row[m] = run_job(base, profiles, ref, m)
                continue
            row[m] = trial(
                base,
                one if m == "one" else profiles,
                ref,
                "point" if m == "one" else m,
                panel,
            )
        result["rows"].append(row)
        print(i, flush=True)
    return result


def main(folder, *, panel=PANEL, methods=METHODS, seed=2059, run_job=None):
    packages = {p: version(p) for p in SOURCE}
    if version("python-dateutil") != "2.9.0.post0" or packages not in (SOURCE, TARGET):
        raise ValueError("Environment drift")
    folder.mkdir(exist_ok=True)
    path = folder / ("source.json" if packages == SOURCE else "target.json")
    if path.exists():
        raise FileExistsError(path)
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        result = measure(
            Path(tmp),
            None if packages == SOURCE else folder / "source.json",
            panel=panel,
            methods=methods,
            seed=seed,
            run_job=run_job,
        )
    with path.open("x") as out:
        json.dump({"packages": packages, **result}, out, separators=(",", ":"))
        out.write("\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
