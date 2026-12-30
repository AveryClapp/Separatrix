"""Source telemetry and independent references for D108."""

import json
import sys
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from . import learn, learn_report
from .run import MIXED_PANEL, ROOT, execute

STUDY = (MIXED_PANEL, learn.OLD, learn.NEW, 2122)


def check_prefix(data, side):
    offset = 0
    for name in ("pooled", "index"):
        prior = learn_report.archive(name)[side]
        end = offset + len(prior["ids"])
        for k in ("ids", "outcomes"):
            if data[k][offset:end] != prior[k]:
                raise ValueError(f"{side} {name} {k} drift")
        offset = end
    return offset


def main(folder):
    panel, old, new, seed = STUDY
    packages = {p: version(p) for p in old}
    if packages not in (old, new):
        raise ValueError("Package drift")
    side = "source" if packages == old else "target"
    folder.mkdir(exist_ok=True)
    path = folder / f"{side}.json"
    if path.exists() or (side == "source" and (folder / "summary.json").exists()):
        raise FileExistsError(path)
    with TemporaryDirectory(dir=ROOT / "build") as temp:
        base = Path(temp)
        skipped = ["tests/apply/test_numba.py", "tests/generic/test_to_xarray.py"]
        files = panel[1][:-24] + sorted(panel[1][-24:] + skipped)
        complete = execute(base, panel, collect=True, files_subset=files)
        if side == "source":
            data = learn.source(base, folder, panel, seed)
        else:
            data = execute(base, panel)
        if data["ids"] != complete:
            raise ValueError("Optional module collection drift")
        print(len(data["ids"]), check_prefix(data, side), flush=True)
        with path.open("xb") as f:
            f.write(learn.encode({"packages": packages, **data}))


def read(folder):
    return {
        name: json.loads((folder / f"{name}.json").read_bytes())
        for name in ("source", "target", "summary")
    }


def verify(data):
    panel, old, new, seed = STUDY
    for side, versions in (("source", old), ("target", new)):
        d = data[side]
        learn_report.verify_panel(d, panel, versions)
        check_prefix(d, side)
        learn_report.check(d["oracle"] if side == "source" else d, len(d["ids"]))
    if data["source"]["oracle_ns"] < data["source"]["oracle"]["process_ns"]:
        raise ValueError("Uncharged reference")
    learn_report.verify_source(data, panel, seed)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
