"""Materialize pinned upstream source and regression oracles under ignored build/."""
import ast
import io
import json
from pathlib import Path
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "cases.json").read_text())
WORK = ROOT / "build/history"


def git(repository, *args):
    """Obtain exact Git objects without changing the upstream checkout."""
    return subprocess.check_output(["git", "-C", repository, *args])


def suite(name, repository, case):
    """Use the same test bytes for all three revisions of a project."""
    test = case["test"]
    source = case["good"] if name in ("click", "packaging") else case["fixed"]
    tests = {test: git(repository, "show", f"{source}:{test}")}
    if name == "click":
        tests["tests/conftest.py"] = git(repository, "show", f"{source}:tests/conftest.py")
    if name == "attrs":
        for path in ("tests/__init__.py", "tests/utils.py", "tests/strategies.py"):
            tests[path] = git(repository, "show", f"{source}:{path}")
    if name == "packaging":
        text = tests[test].decode()
        lines = text.splitlines(keepends=True)
        omit = {"test_comparison_true", "test_comparison_false"}
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.FunctionDef) and node.name in omit:
                start = min(d.lineno for d in node.decorator_list) - 1
                lines[start:node.end_lineno] = ["\n"] * (node.end_lineno - start)
                omit.remove(node.name)
        if omit:
            raise ValueError("Missing Cartesian test methods")
        fixed = git(repository, "show", f"{case['fixed']}:{test}").decode()
        extras = [ast.get_source_segment(fixed, node) for node in ast.parse(fixed).body
                  if isinstance(node, ast.FunctionDef) and node.name.startswith("test_trimmed_release_hash_from_")]
        if len(extras) != 2:
            raise ValueError("Missing release tests")
        tests[test] = ("".join(lines) + "\nfrom packaging.version import _TrimmedRelease\n"
                       + "\n\n".join(extras) + "\n").encode()
    return tests


def prepare(name, case):
    """Verify revision ancestry and copy only local Python source files."""
    repository = ROOT / "build/upstream" / name
    if not repository.exists():
        repository.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "--no-checkout", "--filter=blob:none",
                        f"https://github.com/{case['repo']}.git", repository], check=True)
    if git(repository, "rev-parse", case["bad"] + "^1").decode().strip() != case["good"]:
        raise ValueError("Good revision must be first parent")
    git(repository, "merge-base", "--is-ancestor", case["bad"], case["fixed"])
    tests = suite(name, repository, case)
    package = case["module"].split("/")[0]
    for version in ("good", "bad", "fixed"):
        folder = WORK / name / version
        archive = git(repository, "archive", case[version], "--", f"src/{package}/*.py")
        with tarfile.open(fileobj=io.BytesIO(archive)) as stream:
            for entry in stream:
                if entry.isfile() and entry.name.endswith(".py"):
                    stream.extract(entry, folder, filter="data")
        for path, data in tests.items():
            (folder / path).parent.mkdir(parents=True, exist_ok=True)
            (folder / path).write_bytes(data)
        if name == "humanize":
            # Generated packaging metadata is absent from upstream Git trees.
            (folder / "src/humanize/_version.py").write_text('__version__ = "0+replay"\n')
    print("Prepared", name, flush=True)


if __name__ == "__main__":
    for project, spec in CASES.items():
        prepare(project, spec)
