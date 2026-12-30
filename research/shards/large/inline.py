"""D25R. Plan from each live worker's own collection and cross-check assignments."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from .backend import planner
from .forward import ROOT, SOURCE, TARGET, calibrate, execute, trial
from .run import FFT_PANEL as PANEL
from .run import NDIMAGE_PANEL

METHODS = ["standalone", "hybrid", "matched", "scenario"]


def agree(runs, n):
    plans = [r.pop("shards") for r in runs]
    shards = plans[0]
    if (
        len(shards) != 3
        or any(p != shards for p in plans)
        or sorted(i for s in shards for i in s) != list(range(n))
    ):
        raise ValueError("Worker disagreement or incomplete coverage")
    return shards


def inline_trial(
    base,
    source,
    ref,
    method,
    panel=PANEL,
    *,
    priority=None,
    notify=False,
    feedback=False,
    bytecode=None,
    stable_examples=False,
):
    start = clock()
    path = base / "profiles.json"
    if method != "cyclic":
        path.write_text(json.dumps({k: source[k] for k in ("ids", "samples")}))
    published = clock()

    def worker(i):
        return execute(
            base,
            panel,
            reference=ref,
            bytecode=bytecode,
            stable_examples=stable_examples,
            notify=notify,
            feedback_start=start if feedback else None,
            inline={
                "priority": priority,
                "source": None if method == "cyclic" else str(path),
                "method": method,
                "worker": i,
            },
        )

    with ThreadPoolExecutor(max_workers=3) as pool:
        runs = list(pool.map(worker, range(3)))
    shards = agree(runs, len(ref["ids"]))
    return {
        "publish_ns": published - start,
        "shards": shards,
        "runs": runs,
        "wall_ns": clock() - start,
    }


def measure(base, source, panel=PANEL):
    start = clock()
    oracle = execute(base, panel)
    elapsed = clock() - start
    ref = {"ids": oracle.pop("ids"), "outcomes": oracle.pop("outcomes")}
    print(len(ref["ids"]), elapsed / 1e9, flush=True)
    rows = []
    rng = Random(2051 if panel == NDIMAGE_PANEL else 2050)
    for i in range(7):
        methods = (ND_METHODS if panel == NDIMAGE_PANEL else METHODS).copy()
        rng.shuffle(methods)
        row = {}
        for m in methods:
            row[m] = (
                trial(base, PANEL, source, ref, "matched", planner)
                if m == "standalone"
                else inline_trial(base, source, ref, m, panel)
            )
        rows.append(row)
        print(i, flush=True)
    return {**ref, "oracle": oracle, "oracle_ns": elapsed, "rows": rows}


ND_METHODS = ["cyclic", "matched", "extended", "energy"]


def main(folder, panel=PANEL):
    packages = {p: version(p) for p in SOURCE}
    folder.mkdir(exist_ok=True)
    path = folder / "source.json"
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        if packages == SOURCE:
            result = calibrate(Path(tmp), panel)
            print(len(result["ids"]), result["calibration_ns"] / 1e9, flush=True)
        elif packages == TARGET:
            result = measure(Path(tmp), json.loads(path.read_text()), panel)
            path = folder / "target.json"
        else:
            raise ValueError("Version drift")
    with path.open("x") as out:
        json.dump({"packages": packages, **result}, out, separators=(",", ":"))
        out.write("\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]), NDIMAGE_PANEL if "--ndimage" in sys.argv else PANEL)
