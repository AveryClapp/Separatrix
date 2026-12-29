"""Run D2 via python3 -m research.revisions.replication."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json

from .experiment import HERE, collect, evaluate, summary

SOURCE = HERE / "kernels.c"
CORPUS = [[str(x), str(x + 1)] for x in range(64)]
EDITS = [
    ("clamp", "x > 40", "x > 41", "x >= 41"),
    ("tariff", "x < 24", "x < 23", "x <= 23"),
    ("pulse", "x >= 13", "x >= 14", "x > 12"),
    ("quantize", "x % 8 >= 4", "x % 8 >= 5", "x % 8 > 3"),
    ("cycle", "x % 11 < 5", "x % 11 < 6", "x % 11 <= 4"),
    ("ramp", "x <= 32", "x <= 33", "x < 33"),
]


def run():
    """Reuse D1 scoring and bootstrap with a different execution topology."""
    base = collect(SOURCE, CORPUS)
    rebuild = evaluate(base, collect(SOURCE, CORPUS), "identity", False, -1)
    if rebuild["changed"] or rebuild["scores"]["absolute"]:
        raise ValueError("Identical rebuild diverged")
    text = SOURCE.read_text()
    records = []
    with TemporaryDirectory() as tmp:
        target = Path(tmp) / SOURCE.name
        for route, (symbol, original, moved, equivalent) in enumerate(EDITS):
            start = text.index(f"static int {symbol}(")
            end = text.index("\n}", start)
            body = text[start:end]
            variants = [
                ("boundary", True, body.replace(original, moved)),
                ("value", True, body.replace("return ", "return 1 + ", 1)),
                ("predicate", False, body.replace(original, equivalent)),
                ("redundant", False, body.replace("    if", f"    if (x == {route*9+3}) x += 0;\n    if")),
            ]
            for name, label, edit in variants:
                if edit == body:
                    raise ValueError("Edit did not apply")
                target.write_text(text[:start] + edit + text[end:])
                records.append(evaluate(base, collect(target, CORPUS), name, label, route, symbol))
    result = dict(identity=rebuild, records=records, summary=summary(records))
    (HERE / "replication.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result["summary"], indent=2))


if __name__ == "__main__":
    run()
