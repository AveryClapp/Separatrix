"""D61–62. Transfer file counts from an independent prior collection."""

import json
import sys
import sysconfig
from collections import Counter
from functools import partial
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from .frame import ROOT, SOURCE, execute, main
from .replica import METHODS as CONTROLS
from .reserve import partial_trial
from .route import routed_trial
from .run import CONTAINER_PANEL, EXTENSION_PANEL
from .series import size_route
from .slack import job as baseline

PANELS = {"extension": (EXTENSION_PANEL, 2086), "containers": (CONTAINER_PANEL, 2087)}
COUNTS = ("count", "mixed", "largest", "hedge")
METHODS = [*CONTROLS, "reserve_one", "slack", "budget", *COUNTS]


def score(routes, weights):
    """Worst doubled-file load in twelfths of a common denominator."""
    shared = sum(weights[f][0] for f, w in routes.items() if len(w) > 1)
    worst = 0
    for c in range(2):
        work = [[], [], []]
        for f, w in routes.items():
            if len(w) == 1:
                work[w[0]].append(weights[f][c])
        peak = max(sum(v) + max(v) for v in work)
        column = [v[c] for v in weights.values()]
        worst = max(worst, 12 * peak, 4 * (sum(column) + max(column)))
    return worst + 3 * shared


def route(counts, sizes, method, panel):
    package, names = panel
    if (
        method not in COUNTS
        or len(names) < 4
        or any(
            set(d) != set(names)
            or any(type(x) is not int or x <= 0 for x in d.values())
            for d in [counts, sizes]
        )
    ):
        raise ValueError("Invalid collection manifest")
    if method == "count":
        return size_route(counts, panel)
    n, b = sum(counts.values()), sum(sizes.values())
    weights = {f: (counts[f] * b, sizes[f] * n) for f in names}
    mixed = {f: sum(v) for f, v in weights.items()}

    def candidate(shared):
        private = [f for f in names if f != shared]
        routes = size_route(mixed, (package, private))
        if shared is not None:
            routes[shared] = [0, 1, 2]
        return routes

    if method == "mixed":
        return candidate(None)
    if method == "largest":
        return candidate(max(names, key=counts.__getitem__))
    return min(map(candidate, [None, *names]), key=lambda r: score(r, weights))


def job(base, source, ref, method, *, panel, path):
    if method not in COUNTS:
        return baseline(base, source, ref, method, panel=panel)
    start = clock()
    counts = json.loads(path.read_text())
    root = Path(sysconfig.get_path("platlib")) / panel[0]
    sizes = {f: (root / f).stat().st_size for f in panel[1]}
    routes = route(counts, sizes, method, panel)
    shared = any(len(w) > 1 for w in routes.values())
    elapsed = clock() - start
    if shared:
        result = partial_trial(base, ref, method, panel, lambda: routes)
    else:
        result = routed_trial(
            base, None, ref, "static", panel=panel, router=lambda _: routes
        )
    for k in ("route_ns", "publish_ns", "wall_ns"):
        result[k] += elapsed
    result.update(sizes=sizes, counts=counts)
    return result


def frequencies(ids):
    return Counter(n.split("::", 1)[0] for n in ids)


if __name__ == "__main__":
    panel, seed = PANELS[sys.argv[1]]
    folder = Path(sys.argv[2])
    path = folder / "counts.json"
    main(
        folder,
        panel=panel,
        methods=METHODS,
        seed=seed,
        run_job=partial(job, panel=panel, path=path),
    )
    if version("pandas") == SOURCE["pandas"]:
        prior = json.loads((folder / "source.json").read_text())
        with TemporaryDirectory(dir=ROOT / "build") as tmp:
            start = clock()
            ids = execute(Path(tmp), panel, collect=True)
            collected = clock()
            counts = frequencies(ids)
            with path.open("x") as out:
                json.dump(counts, out)
            finish = clock()
        if ids != prior["ids"]:
            raise ValueError("Prior collection drift")
        with (folder / "collection.json").open("x") as out:
            json.dump(
                {
                    "ids": ids,
                    "collect_ns": collected - start,
                    "wall_ns": finish - start,
                },
                out,
            )
