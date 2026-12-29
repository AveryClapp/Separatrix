"""D15. Exercise json-c's real CMake/Ninja graph in isolated temporary roots."""
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import platform
from random import Random
import re
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from separatrix.scheduling import largest_sources_first
from .run import WORK

REV = "41a55cfcedb54d9c1874f2f0eb07b504091d7e37"
TESTS = ("test_compare", "test_deep_copy", "test_int_add", "test_object_iterator", "test_visit")
METHODS = ("original", "shuffle", "size")
STEPS = ("cold", "repeat", "source", "header")
PREFIX = "build CMakeFiles/json-c.dir/"


def command(root, *args, env=None):
    proc = subprocess.run(args, cwd=root, capture_output=True, timeout=180, env=env)
    if proc.returncode:
        raise RuntimeError((proc.stdout[-1400:], proc.stderr[-700:]))
    return proc.stdout


def configure(root):
    src = root/"src"
    repo = WORK/"json-c"
    if not repo.exists():
        command(root, "git", "clone", "-q", "--depth=1", "--no-checkout", "--branch",
                "json-c-0.18-20240915", "https://github.com/json-c/json-c.git", repo)
    data = command(repo, "git", "archive", REV)
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        tar.extractall(src, filter="data")
    start = clock()
    command(root, "cmake", "-S", "src", "-B", "out", "-G", "Ninja",
            "-DCMAKE_BUILD_TYPE=Release", "-DBUILD_SHARED_LIBS=OFF",
            "-DBUILD_TESTING=ON", "-DDISABLE_WERROR=ON", "-DBUILD_APPS=OFF")
    elapsed = clock()-start
    (root/"out").rename(root/"template")
    return elapsed


def declarations(graph):
    """Recognize the pinned template only. Keep object-specific variables intact."""
    chunks = graph.split("\n\n")
    indices = [i for i, s in enumerate(chunks) if s.startswith(PREFIX)]
    if len(indices)!=14 or indices != list(range(indices[0],indices[0]+14)):
        raise ValueError("Unexpected json-c graph layout")
    commands = {}
    for i in indices:
        chunk = chunks[i]
        name = chunk[len(PREFIX):].split(".o:", 1)[0]
        if (not re.fullmatch(r"\w+\.c", name) or f"/{name} || " not in chunk.splitlines()[0]
                or not all(line.startswith("  ") for line in chunk.splitlines()[1:]) or name in commands):
            raise ValueError("Unrecognized object stanza")
        commands[name] = chunk
    return chunks, indices, commands


def rewrite(src, path, method, rng):
    chunks, indices, commands = declarations(path.read_text())
    order = list(commands)
    if method == "shuffle":
        rng.shuffle(order)
    elif method == "size":
        order = largest_sources_first(order, src)
    else:
        raise ValueError(method)
    for i, name in zip(indices, order):
        chunks[i] = commands[name]
    path.write_text("\n\n".join(chunks))
    return order


def dispatch(out, step, workers=1):
    env = dict(os.environ, NINJA_STATUS="D15ACTION %f/%t ")
    start = clock()
    log = command(out, "ninja", "-j4", *TESTS, env=env)
    built = clock()
    report = command(out, "ctest", f"-j{workers}", "-R", "^("+"|".join(TESTS)+")$", "--output-on-failure")
    end = clock()
    if sorted(re.findall(r"Test\s+#\d+: (\w+) .*?Passed\s", report.decode())) != sorted(TESTS):
        raise ValueError(report[-700:])
    records = (out/".ninja_log").read_text().splitlines()[1:]
    # Log compaction can occur. Count only actions from this invocation.
    count = len(re.findall(rb"(?m)^D15ACTION ", log))
    actions = {}
    for line in records[len(records)-count:]:
        a, b, _, name, *_ = line.split("\t")
        actions[name] = [int(a),int(b)-int(a)]
    if count != len(actions) or (step=="repeat") != (count == 0):
        raise ValueError((step,count,log[-400:]))
    outputs = tuple((out/"tests"/test).read_bytes() for test in TESTS)
    return dict(build=built-start, tests=end-built, total=end-start, actions_ms=actions), outputs


ARMS = ("original-1", "size-1", "original-4", "size-4")


def run(parallel=False):
    WORK.mkdir(parents=True, exist_ok=True)
    rng, shuffle = Random(2041 if parallel else 2039), Random(2040)
    with TemporaryDirectory(dir=WORK) as tmp:
        root = Path(tmp)
        config = configure(root)
        src, out = root/"src", root/"out"
        graph = (root/"template/build.ninja").read_text()
        _, _, commands = declarations(graph)
        sizes = {name:(src/name).stat().st_size for name in commands}
        rows, expected, actions = [], None, {}
        for block in range(7):
            methods = list(ARMS if parallel else METHODS)
            rng.shuffle(methods)
            for arm in methods:
                method, workers = arm.split("-") if parallel else (arm, 1)
                shutil.copytree(root/"template", out)
                cost, order = 0, list(commands)
                if method != "original":
                    start = clock()
                    order = rewrite(src, out/"build.ninja", method, shuffle)
                    cost = clock()-start
                actual = (out/"build.ninja").read_text()
                if sorted(actual.split("\n\n")) != sorted(graph.split("\n\n")):
                    raise ValueError("Graph change beyond permutation")
                steps = {}
                for step in STEPS:
                    if step == "source":
                        (src/"json_object.c").touch()
                    elif step == "header":
                        (src/"json_object.h").touch()
                    files = [out/"tests"/"testSubDir"/(n+".test")/(n+".out") for n in TESTS]
                    if parallel:
                        for file in files:
                            file.unlink(missing_ok=True)
                    record, output = dispatch(out, step, int(workers))
                    if parallel:
                        output += tuple(file.read_bytes() for file in files)
                    if expected is None:
                        expected = output
                    if (expected != output or (out/"build.ninja").read_text() != actual or
                            actions.setdefault(step,set(record["actions_ms"])) != set(record["actions_ms"])):
                        raise ValueError("Evidence, graph or action drift")
                    steps[step] = record
                rows.append(dict(block=block, method=arm, order=order, plan=cost, steps=steps))
                print(block, arm, flush=True)
                shutil.rmtree(out)
        return dict(configuration=config, sizes=sizes, rows=rows,
                    digests=[sha256(data).hexdigest() for data in expected],
                    machine=platform.machine(), tools={tool: command(root, tool,"--version").decode().splitlines()[0]
                                                       for tool in ("cmake","ninja","clang")})


if __name__ == "__main__":
    if sys.argv[2:] not in ([], ["--parallel"]):
        raise SystemExit("Usage: cmake_panel OUTPUT [--parallel]")
    data = run(parallel=bool(sys.argv[2:]))
    with Path(sys.argv[1]).open("x") as out:
        json.dump(data, out, indent=2)
        out.write("\n")
