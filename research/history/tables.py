"""Regenerate the D3 descriptive tables from the raw observation records."""
import json
from .benchmark import summarize
from .order import POLICIES
from .prepare import HERE

LABEL = {"original": "Collection", "random": "Random", "shortest": "Shortest first",
         "total": "Total lines", "additional": "Additional lines", "changed": "Changed functions",
         "sensitivity": "Sensitivity"}


def tables(data):
    """Verify the summary and emit repository-level tables with equal project weights."""
    summary = summarize(data["cases"])
    if summary != data["summary"]:
        raise ValueError("Observation summary differs from stored results")
    cases = summary["medians"]
    lines = []
    for metric, heading in [("wall_ns", "Warm wall time, ms"), ("rank", "First failing rank"),
                            ("loop_ns", "Test loop, ms"), ("order_ns", "Ordering, ms"),
                            ("cold_ns", "Cold cost, ms")]:
        lines.extend([f"## {heading}", "", "| Policy | " + " | ".join(cases) + " |",
                      "|:---|" + "---:|" * len(cases)])
        for p in POLICIES:
            values = [case[p][metric] for case in cases.values()]
            formatted = [str(v) if metric == "rank" else f"{v/1e6:.2f}" for v in values]
            lines.append("| " + LABEL[p] + " | " + " | ".join(formatted) + " |")
        lines.append("")
    lines.extend(["## Sensitivity relative to each policy", "",
                  "Ratios below 1 favor sensitivity. Wins are strict comparisons of per-case warm medians.", "",
                  "| Comparator | Warm geometric mean | Warm wins | Worst warm ratio | Cold geometric mean |",
                  "|:---|---:|---:|---:|---:|"])
    for p in POLICIES[:-1]:
        row = summary["ratios"][p]
        w = row["wall_ns"]
        lines.append(f"| {LABEL[p]} | {w['geomean']:.3f} | {w['wins']}/{len(cases)} | "
                     f"{w['worst']:.3f} | {row['cold_ns']['geomean']:.3f} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(tables(json.loads((HERE / "results.json").read_text())), end="")
