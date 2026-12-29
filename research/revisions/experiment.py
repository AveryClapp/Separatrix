"""Run D1 from repository root via python3 -m research.revisions.experiment."""
from collections import defaultdict
import json
from pathlib import Path
from random import Random
from statistics import fmean
from tempfile import TemporaryDirectory

from separatrix.revisions.collect import collect
from separatrix.revisions.measure import compare, hit_probability, interval, schedule

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "pipeline.c"
CORPUS = [[str(17*r + x), str(17*r + x + 1)] for r in range(6) for x in range(16)]
BUDGETS = (1, 4, 8)


def variants(route):
    """Apply the six predeclared edit classes to one decision function."""
    text = SOURCE.read_text()
    start = text.index(f"static int decide{route}(")
    end = text.index("\n}", start)
    body = text[start:end]
    original, moved, rewritten = [
        ("x < 5", "x < 6", "x <= 4"), ("x >= 9", "x >= 10", "x > 8"),
        ("x <= 11", "x <= 12", "x < 12"), ("x > 3", "x > 4", "x >= 4"),
        ("x == 7", "x == 8", "7 == x"), ("x != 14", "x != 15", "14 != x"),
    ][route]
    rare = (3*route + 2) % 17
    edits = [
        ("boundary", True, body.replace(original, moved)),
        ("rare", True, body.replace("    if", f"    if (x == {rare}) return 99;\n    if")),
        ("value", True, body.replace("y + 10", "y + 11")),
        ("predicate", False, body.replace(original, rewritten)),
        ("redundant", False, body.replace("    if", f"    if (x == {rare}) y += 0;\n    if")),
        ("arithmetic", False, body.replace("y + 10", "10 + y")),
    ]
    for name, regression, changed in edits:
        if body == changed:
            raise ValueError("Edit did not apply")
        yield name, regression, text[:start] + changed + text[end:]


def evaluate(base, head, name, regression, route, symbol=None):
    """Use observable output only for labels and post-ranking evaluation."""
    shared = base.hashes.keys() & head.hashes.keys()
    changed = {f for f in shared if base.hashes[f] != head.hashes[f]}
    if shared != set(base.hashes) or shared != set(head.hashes):
        raise ValueError("Unexpected function misalignment")
    if changed - {symbol or f"decide{route}"}:
        raise ValueError(f"Unexpected edit scope: {changed}")
    region, policies = schedule(base.pairs, changed)
    rows = compare(base.pairs, head.pairs, shared)
    detected = [a != b for a, b in zip(base.outputs, head.outputs)]
    if any(detected) != regression:
        raise ValueError(f"Label failure for {route}/{name}")
    hits = {str(k): {p: hit_probability(scores, detected, k) for p, scores in policies.items()}
            for k in BUDGETS} if regression else None
    return dict(route=route, edit=name, regression=regression, detected=sum(detected),
                changed=sorted(changed), region=sorted(region), hits=hits,
                scores={key: max(row[key] for row in rows) for key in ("absolute", "head", "coverage_change")},
                functions=rows)


def auc(records, key):
    """Tie-aware probability of ranking a regression above a control."""
    positive = [r["scores"][key] for r in records if r["regression"]]
    negative = [r["scores"][key] for r in records if not r["regression"]]
    return fmean((a > b) + .5 * (a == b) for a in positive for b in negative)


def summary(records):
    """Equal-weight revision scores and paired route-cluster intervals."""
    routes = defaultdict(list)
    for row in records:
        routes[row["route"]].append(row)

    def aggregate(rows):
        aucs = {key: auc(rows, key) for key in rows[0]["scores"]}
        detection = {str(k): {p: fmean(r["hits"][str(k)][p] for r in rows if r["regression"])
                              for p in ("cut", "coverage", "local", "uniform")} for k in BUDGETS}
        return aucs, detection

    def differences(aucs, rates):
        return {**{"auc_vs_" + k: aucs["absolute"] - aucs[k] for k in ("head", "coverage_change")},
                **{"hit_vs_" + k: rates["4"]["cut"] - rates["4"][k] for k in ("coverage", "local")}}

    aucs, rates = aggregate(records)
    rng = Random(42)
    bootstrap = defaultdict(list)
    for _ in range(2000):
        rows = [r for route in rng.choices(sorted(routes), k=len(routes)) for r in routes[route]]
        for key, diff in differences(*aggregate(rows)).items():
            bootstrap[key].append(diff)
    bounds = {key: interval(values) for key, values in bootstrap.items()}
    diffs = differences(aucs, rates)
    return dict(auc=aucs, detection=rates, differences=diffs, intervals=bounds,
                advance_a=aucs["absolute"] >= .75 and all(bounds[k][0] > 0 for k in bounds if k.startswith("auc")),
                advance_b=all(diffs[k] >= .05 and bounds[k][0] > 0 for k in bounds if k.startswith("hit")))


def run():
    """Abort rather than excluding failed edits from the fixed cohort."""
    base = collect(SOURCE, CORPUS)
    rebuild = evaluate(base, collect(SOURCE, CORPUS), "identity", False, -1)
    if rebuild["changed"] or rebuild["scores"]["absolute"] != 0:
        raise ValueError("Identical rebuild diverged")
    records = []
    with TemporaryDirectory() as tmp:
        target = Path(tmp) / SOURCE.name
        for route in range(6):
            for name, label, source in variants(route):
                target.write_text(source)
                records.append(evaluate(base, collect(target, CORPUS), name, label, route))
            print(f"Validated route {route}", flush=True)
    result = dict(identity=rebuild, records=records, summary=summary(records))
    (HERE / "results.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result["summary"], indent=2))


if __name__ == "__main__":
    run()
