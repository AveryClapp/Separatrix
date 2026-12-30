"""D113. Preserve the dateutil regression replay under filter reuse."""

import gzip
import json
import sys
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory

from . import filter_cache, live, stream, stream_failure
from .dependency_report import first
from .learn import ROOT, encode

METHODS = ["median", "bytes", "bytes_first", "hint", "cached_hint"]
SEED = 3107


def extra(base, profiles, ref, method, priority):
    if method != "cached_hint":
        return stream_failure.extra(base, profiles, ref, method, priority)
    return stream.trial(
        base,
        ref,
        "stream_bytes",
        stream_failure.PANEL,
        feedback=True,
        priority="dateutil",
        prior=profiles["ids"],
        filter_cache=True,
    )


def render(data):
    sizes = data["rows"][0]["bytes"]["sizes"]
    for row in data["rows"]:
        for m, t in row.items():
            filter_cache.audit_counts(t, m == "cached_hint")
    replay = partial(stream_failure.replay, method="hint", sizes=sizes)
    stream_failure.report(
        data,
        methods=METHODS,
        seed=SEED,
        dynamic={"hint": replay, "cached_hint": replay},
        title="D113 · warning filters on three known pandas failures",
        comparisons=[("cached_hint", METHODS[:-1])],
    )
    for label, fn in (("Detection", first), ("Wall", lambda t: t["wall_ns"])):
        times = [[fn(row[m]) for row in data["rows"]] for m in ("hint", "cached_hint")]
        wins, gain, lo, hi = live.compare(*times)
        print(
            f"\n{label} saved vs hint, {wins}/7 wins, {gain:.2%} [{lo:.2%}, {hi:.2%}]"
        )


def archive():
    with gzip.open(live.HERE / "filter_failures.json.gz", "rt") as f:
        return json.load(f)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        data = archive()
    else:
        path = Path(sys.argv[1])
        if path.exists():
            data = json.loads(path.read_bytes())
        else:
            with TemporaryDirectory(dir=ROOT / "build") as temp:
                data = stream_failure.measure(
                    Path(temp), methods=METHODS, seed=SEED, extra=extra
                )
            with path.open("xb") as f:
                f.write(encode(data))
    render(data)
