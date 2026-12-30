"""D114 and D116. Prioritize literal dependency mentions with no history."""

import json
import sys
import sysconfig
from importlib.metadata import version
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from . import datetime_reference as dates
from . import dependency, series, stream
from .learn import ROOT, encode

METHODS = ["median", "bytes", "bytes_first", "local", "hint", "literal"]
PANELS = {"series": (series.PANEL, 3108), "datetime": (dates.PANEL, 3109)}


def rank(files, matches):
    if not set(matches) <= set(files) or len(matches) != len(set(matches)):
        raise ValueError("Invalid literal matches")
    return sorted(files, key=lambda f: f not in matches)


def trial(base, panel, ref, m, profiles):
    if m == "median":
        return series.inline_trial(base, profiles, ref, m, panel, feedback=True)
    root = Path(sysconfig.get_path("platlib")) / panel[0]
    if m.startswith("bytes"):
        sizes = {}

        def router(_):
            sizes.update({f: (root / f).stat().st_size for f in panel[1]})
            return series.size_route(sizes, panel)

        t = series.routed_trial(
            base,
            None,
            ref,
            "static",
            panel=panel,
            router=router,
            priority="dateutil" if m == "bytes_first" else None,
            feedback=True,
        )
        t["sizes"] = sizes
        return t
    matches = []

    def dispatch():
        values = {}
        for f in panel[1]:
            content = (root / f).read_bytes()
            values[f] = [len(content)]
            if b"dateutil" in content:
                matches.append(f)
        return rank(stream.order(panel, values, "stream_bytes"), matches), False

    t = stream.trial(
        base,
        ref,
        "stream_bytes",
        panel,
        feedback=True,
        priority="dateutil",
        prior=profiles["ids"] if m == "hint" else None,
        dispatch=dispatch if m == "literal" else None,
    )
    if m == "literal":
        t["matches"] = matches
    return t


def measure(base, project, folder):
    versions = {p: version(p) for p in dependency.PINS}
    if versions != dependency.PINS:
        raise ValueError("Dependency drift")
    panel, seed = PANELS[project]
    start = clock()
    source = (
        dependency.recorded()["source"]
        if project == "series"
        else json.loads((folder / "source.json").read_bytes())
    )
    profiles = series.history(source, "protocol_us")
    load = clock() - start
    data = {"versions": versions, "load_ns": load, "rows": []}
    if project == "series":
        ref = dependency.reference(source)
    else:
        target = json.loads((folder / "target.json").read_bytes())
        ref = {k: target[k] for k in ("ids", "outcomes")}
        if ref["ids"] != source["ids"] or dates.changed(
            source, ref["outcomes"], extended=True
        ) != (target["failures"], target["errors"]):
            raise ValueError("Failure drift")
        data.update(source=source, target=target)
    rng = Random(seed)
    for i in range(7):
        order = METHODS.copy()
        rng.shuffle(order)
        row = {}
        for m in order:
            row[m] = trial(
                base, panel, ref, m, profiles if m in ("median", "hint") else None
            )
        data["rows"].append(row)
        print(i, flush=True)
    return data


if __name__ == "__main__":
    path = Path(sys.argv[2])
    if path.exists():
        raise FileExistsError(path)
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        result = measure(Path(tmp), sys.argv[1], path.parent)
    with path.open("xb") as out:
        out.write(encode(result))
