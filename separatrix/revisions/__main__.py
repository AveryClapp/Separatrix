"""Report paired response changes without using them as a correctness oracle."""
import argparse
import json
from pathlib import Path
from random import Random
import re
from tempfile import TemporaryDirectory

from .collect import collect, compile_ir
from .measure import compare, schedule


def plan(base, hashes, experimental_cut=False):
    """Use only static head fingerprints and baseline observations to order pairs."""
    before, after = set(base.hashes), set(hashes)
    changed = {f for f in before if base.hashes[f] != hashes.get(f)}
    region, ranks = schedule(base.pairs, changed, use_cut=experimental_cut)
    policy = "cut" if experimental_cut else "local"
    order = list(range(len(base.pairs)))
    Random(42).shuffle(order)
    order.sort(key=ranks[policy].__getitem__, reverse=True)
    no_evidence = not any(coverage for coverage in ranks["coverage"])
    if no_evidence:
        order.sort()
    return {"policy": "input" if no_evidence else policy, "order": order,
            "changed": sorted(changed & after), "added": sorted(after - before),
            "removed": sorted(before - after), "region": sorted(region),
            "unreached_changes": sorted(changed - set().union(*(p.reached for p in base.pairs)))}


def report(base_source, head_source, corpus, *, experimental_cut=False, plan_only=False):
    """Collect all outputs separately from sensitivity or stop before head execution."""
    base = collect(base_source, corpus)
    with TemporaryDirectory() as work:
        _, hashes = compile_ir(head_source, Path(work))
    priority = plan(base, hashes, experimental_cut)
    result = {"format": 1, "pairs": len(corpus), "plan": priority, "mode": "plan"}
    if plan_only:
        return result
    head = collect(head_source, corpus, order=priority["order"])
    if hashes != head.hashes:
        raise ValueError("Head fingerprints changed between scheduling and collection")
    shared = base.hashes.keys() & hashes.keys()
    result.update(mode="comparison", functions=compare(base.pairs, head.pairs, shared),
                  output_changes=[i for i, (a, b) in enumerate(zip(base.outputs, head.outputs)) if a != b])
    return result


def markdown(result):
    """Render bounded Markdown with no raw inputs, program outputs or paths."""
    p = result["plan"]
    lines = ["## Separatrix · revision comparison", "",
             f"{result['pairs']} input pairs · {len(p['changed'])} changed functions · "
             f"{len(p['added'])} added · {len(p['removed'])} removed", "",
             f"Ordering: **{p['policy']}**. First pair indices (zero-based): "
             + ", ".join(map(str, p["order"][:8])) + "."]
    if p["unreached_changes"] or p["added"]:
        lines.extend(["", "Some edits have no baseline execution evidence."])
    if p["policy"] == "cut":
        lines.extend(["", "Experimental minimum cut. No demonstrated advantage over local ordering."])
    if result["mode"] == "plan":
        return "\n".join(lines + ["", "Plan only. The head program did not run."]) + "\n"

    rows = result["functions"]
    lines.extend(["", f"**{len(result['output_changes'])} pairs changed stdout** · "
                  f"{len(rows)} aligned functions · all pairs executed.", "",
                  "| Function | Base | Head | Mean absolute shift | Signed shift (95% interval) |",
                  "|:--|--:|--:|--:|--:|"])
    for row in rows[:10]:
        name = re.sub(r"[^a-zA-Z0-9_.$-]", "_", row["function"])[:100]
        lo, hi = row["interval"]
        lines.append(f"| `{name}` | {row['base']:.4f} | {row['head']:.4f} | "
                     f"{row['absolute']:.4f} | {row['signed']:+.4f} [{lo:+.4f}, {hi:+.4f}] |")
    lines.extend(["", "Intervals describe paired resampling. Scores can miss value changes and "
                  "react to harmless branches. No correctness verdict or test skipping."])
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("head", type=Path)
    parser.add_argument("--pairs", type=Path, required=True, help='JSON array of ["x","y"] arguments')
    parser.add_argument("--experimental-cut", action="store_true")
    parser.add_argument("--plan-only", action="store_true")
    parser.add_argument("--json", type=Path, help="Write full measurements and zero-based pair order")
    parser.add_argument("--markdown", type=Path, help="Write a concise GitHub job summary")
    args = parser.parse_args()
    result = report(args.base, args.head, json.loads(args.pairs.read_text()),
                    experimental_cut=args.experimental_cut, plan_only=args.plan_only)
    if args.json:
        args.json.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    text = markdown(result)
    if args.markdown:
        args.markdown.write_text(text)
    print(text)


if __name__ == "__main__":
    main()
