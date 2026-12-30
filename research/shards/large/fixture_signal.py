"""Infer pytest fixture names from dependency strings and imports."""

import ast
import re


def fixtures(source, dependency):
    if not dependency:
        raise ValueError("Missing dependency name")
    tree = ast.parse(source)
    affected = set()
    candidates = set()
    edges = []
    aliases = []
    for item in tree.body:
        if isinstance(item, (ast.Import, ast.ImportFrom)):
            for alias in item.names:
                module = item.module if isinstance(item, ast.ImportFrom) else alias.name
                if module and module.split(".")[0] == dependency:
                    affected.add(alias.asname or alias.name.split(".")[0])
        if isinstance(item, ast.Assign):
            for target in item.targets:
                if isinstance(target, ast.Name):
                    edges.append((target.id, item.value))
                    if isinstance(item.value, ast.Name):
                        aliases.append((target.id, item.value.id))
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for dec in item.decorator_list:
                name = dec.func if isinstance(dec, ast.Call) else dec
                if (
                    isinstance(name, ast.Attribute)
                    and name.attr == "fixture"
                    and isinstance(name.value, ast.Name)
                    and name.value.id == "pytest"
                ):
                    candidates.add(item.name)
                    edges.append((item.name, dec))
    graph = {}
    for key, expr in edges:
        for node in ast.walk(expr):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                graph.setdefault(node.id, set()).add(key)
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and dependency in node.value
            ):
                affected.add(key)

    def closure(seeds, links):
        pending = list(seeds)
        seen = set(seeds)
        while pending:
            for key in links.get(pending.pop(), ()):
                if key not in seen:
                    seen.add(key)
                    pending.append(key)
        return seen

    links = {}
    for alias, original in aliases:
        links.setdefault(original, set()).add(alias)
    return sorted(closure(candidates & closure(affected, graph), links))


def pattern(names):
    if not names:
        return None
    return re.compile(
        rb"\b(?:" + b"|".join(re.escape(n.encode()) for n in names) + rb")\b"
    )
