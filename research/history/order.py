"""Prioritize from good-revision observations and static source changes only."""
import ast
import json
import random

POLICIES = ("original", "random", "shortest", "total", "additional", "changed", "sensitivity")


def functions(source):
    """Map Python qualified function names to location-independent ASTs."""
    definitions = {}

    def visit(node, prefix):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            name = prefix + node.name
            definitions.setdefault(name, []).append(ast.dump(node))
            prefix = name + ".<locals>."
        elif isinstance(node, ast.ClassDef):
            prefix += node.name + "."
        for child in ast.iter_child_nodes(node):
            visit(child, prefix)

    visit(ast.parse(source), "")
    return definitions


def additional(lines):
    """Greedy additional line coverage with resets and stable collection ties."""
    remaining = dict(enumerate(map(set, lines)))
    result = []
    covered = set()
    while remaining:
        best = max(remaining, key=lambda i: len(remaining[i] - covered))
        if not remaining[best] - covered:
            if not covered:
                return result + list(remaining)
            covered.clear()
            continue
        covered.update(remaining.pop(best))
        result.append(best)
    return result


def prioritize(policy, seed, size, directory):
    """Build a full permutation. Cache inputs contain no failing test labels."""
    order = list(range(size))
    if policy == "original":
        return order
    if policy == "random":
        random.Random(seed).shuffle(order)
        return order

    def load(name):
        rows = json.loads((directory / (name + ".json")).read_text())
        if len(rows) != size:
            raise ValueError("Profile does not match suite size")
        return rows

    if policy == "shortest":
        return sorted(order, key=load("shortest").__getitem__)
    if policy == "total":
        lines = load("lines")
        return sorted(order, key=lambda i: -len(lines[i]))
    if policy == "additional":
        return additional(load("lines"))
    if policy not in ("changed", "sensitivity"):
        raise ValueError(policy)
    old, new = (functions((directory / f"{v}.py").read_text()) for v in ("good", "bad"))
    changed = {name for name in old if old[name] != new.get(name)}
    reached = [len(changed.intersection(row)) for row in load("reached")]
    if policy == "changed":
        return sorted(order, key=lambda i: -reached[i])
    scores = load("sensitivity")
    active = sorted(changed)
    return sorted(order, key=lambda i: (-sum(scores[i].get(f, 0.) for f in active), -reached[i]))
