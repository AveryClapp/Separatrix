"""Exploratory post-D3 checks. No new wall times and no changes to the primary analysis."""
import json
from random import Random
from statistics import median

from .benchmark import neighbor_scores, summarize
from .prepare import HERE
from .replay import invoke


def first_rank(order, failures):
    """One-based earliest hit from the confirmed full-suite failure set."""
    return next(rank for rank, i in enumerate(order, 1) if i in failures)


def ranks(traces, order, changed, failures):
    """Recompute both neighbors and tie-breaking after permuting collection."""
    permuted = [traces[i] for i in order]
    weights = neighbor_scores(permuted)
    scores = {i: sum(row.get(f, 0.) for f in changed) for i, row in zip(order, weights)}
    counts = {i: len(row.keys() & set(changed)) for i, row in zip(order, weights)}
    coverage = sorted(order, key=lambda i: -counts[i])
    sensitivity = sorted(coverage, key=lambda i: -scores[i])
    return {p: first_rank(indices, failures) for p, indices in [
        ("original", order), ("changed", coverage), ("sensitivity", sensitivity)]}


def probe(name, case):
    """Reuse fresh G traces and require exact agreement on the published ranks."""
    good = invoke(name, "good", "trace")
    traces = [[tuple(event) for event in trace] for trace in good["traces"]]
    failures = {good["ids"].index(test) for test in case["failures"]}
    if len(traces) != case["tests"]:
        raise ValueError("Unexpected test count")
    order = list(range(len(traces)))
    changed = case["profile"]["changed"]
    original = ranks(traces, order, changed, failures)
    for row in case["observations"]:
        if row["policy"] in original and row["rank"] != original[row["policy"]]:
            raise ValueError(f"Baseline replay diverged in {name}")
    rng = Random(2027)
    runs = []
    for _ in range(200):
        shuffled = order.copy()
        rng.shuffle(shuffled)
        runs.append(ranks(traces, shuffled, changed, failures))
    return {"published": original,
            "median_rank": {p: median(r[p] for r in runs) for p in original},
            "versus_changed": {
                "wins": sum(r["sensitivity"] < r["changed"] for r in runs),
                "ties": sum(r["sensitivity"] == r["changed"] for r in runs),
                "losses": sum(r["sensitivity"] > r["changed"] for r in runs)}}


def main():
    """Compute equal-weight delete-one ratios and deterministic ordering stress tests."""
    cases = json.loads((HERE / "results.json").read_text())["cases"]
    result = {}
    for name, case in cases.items():
        rest = {n: c for n, c in cases.items() if n != name}
        summary = summarize(rest)
        result[name] = {"excluding_this_case": {
            p: summary["ratios"][p]["wall_ns"]["geomean"]
            for p in ("original", "changed", "shortest")},
            "shuffles": probe(name, case)}
        print(name, result[name], flush=True)
    (HERE / "robustness.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
