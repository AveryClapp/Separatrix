"""D59. Estimate pytest parameter multiplicity without importing the suite."""

import ast
from math import prod

from .series import size_route


def multiplicity(node):
    count = 1
    for call in node.decorator_list:
        if not isinstance(call, ast.Call):
            continue
        name = getattr(call.func, "attr", getattr(call.func, "id", None))
        if name != "parametrize":
            continue
        values = (
            call.args[1]
            if len(call.args) > 1
            else next((k.value for k in call.keywords if k.arg == "argvalues"), None)
        )
        count *= (
            max(1, len(values.elts))
            if isinstance(values, (ast.List, ast.Tuple))
            and not any(isinstance(x, ast.Starred) for x in values.elts)
            else 2
        )
    return count


def estimate(raw):
    def count(nodes):
        return sum(
            multiplicity(n)
            for n in nodes
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
            and n.name.startswith("test_")
        )

    body = ast.parse(raw).body
    total = count(body)
    for node in body:
        if isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            total += multiplicity(node) * count(node.body)
    return max(1, total)


def placement(values, method, panel):
    package, names = panel
    if (
        method not in ("expanded", "budget")
        or len(names) < 4
        or set(names) != set(values)
        or any(
            len(v) != 4 or any(type(x) is not int or x <= 0 for x in v)
            for v in values.values()
        )
    ):
        raise ValueError("Invalid expansion features")
    totals = list(map(sum, zip(*values.values())))
    unit = prod(totals)
    factors = [k * (unit // t) for k, t in zip((1, 1, 1, 3), totals)]
    scores = {f: sum(x * k for x, k in zip(v, factors)) for f, v in values.items()}
    shared = []
    used = 0
    if method == "budget":
        for f in sorted(names, key=lambda f: -scores[f])[: min(3, len(names) - 3)]:
            used += values[f][-1]
            if shared and 3 * used > totals[-1]:
                break
            shared.append(f)
    routes = size_route(scores, (package, [f for f in names if f not in shared]))
    routes.update({f: [0, 1, 2] for f in shared})
    return routes
