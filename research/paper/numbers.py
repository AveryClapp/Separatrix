"""Build the manuscript tables from archived timing records, without upstream code."""
import json
from pathlib import Path

from statistics import median
from research.domains.report import evaluate
from research.domains.live_report import summarize as live
from research.history.benchmark import summarize as history
from research.speed.report import summarize, DATA
from research.speed.goal import STEPS

HERE = Path(__file__).parent


def numbers():
    study = json.loads((HERE.parent / "history/results.json").read_text())
    medians = history(study["cases"])["medians"]
    rows = []
    for name, timings in medians.items():
        values = [timings[p] for p in ("original", "changed", "sensitivity", "shortest")]
        rows.append([name] + [f"{v['wall_ns']/1e6:.2f} ({v['rank']})" for v in values])
    four = summarize(json.loads(DATA.read_text())["rows"])
    five = summarize(json.loads(DATA.with_name("snapshots.json").read_text())["rows"], True)
    labels = ["Cold", "Repeat parent", "Break Click", "Repeat failure", "Repair Click",
              "Break all", "Repair all", "Repeat repair", "Sequence"]
    comparison = []
    if len(labels) != len(STEPS) + 1:
        raise ValueError("Missing transition label")
    for label, step in zip(labels, (*STEPS, "sequence")):
        f, g = four[step], five[step]
        comparison.append([label, *[f"{x:.2f}" for x in f["ms"]], f"{f['speed']:.2f}",
                           f"{g['ms'][0]:.2f}", f"{g['ms'][1]:.3f}", f"{g['speed']:.2f}"])
    domains, models = [], []
    for name, r in evaluate().items():
        s = r["sequence"]
        domains.append([name, f"{s['median']:.2f} ({s['minimum']:.2f}–{s['maximum']:.2f})",
                        *[f"{v:.2f}" for v in (r["edits"]["median"], r["repeat"]["median"],
                                               r["marginal"], r["joint"])]])
        for fee in (1, 10):
            rec = r["fees"][fee]
            models.append([name, str(fee), *[f"{rec['ratios'][k]:.3f}" for k in
                          ("whole", "single", "independent", "joint")], f"{rec['thermal']['bits']:.2f}"])
    ratios = [[name, *[f"{median(a/b for a, b in zip(v[m], v['single'])):.3f}"
                       for m in ("independent", "joint")]] for name, v in live()]
    return dict(live=ratios, history=rows, comparison=comparison, domains=domains, models=models,
                d5={k: {"speed": f"{v['speed']:.2f}"} for k, v in five.items()})


if __name__ == "__main__":
    print(json.dumps(numbers(), indent=2))
