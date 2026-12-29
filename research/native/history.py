"""Rebuild real Lua snapshots in first-parent order. Every trial runs all tests."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
from random import Random
import re
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock, process_time_ns

from separatrix.artifacts import Artifacts
from .run import WORK, METHODS, sources, prepare

TIP = "7eb1ed21b7057ab5f1b921f8271eddcf13659737"
TESTS = ("vararg.lua", "utf8.lua", "pm.lua")


def snapshots():
    sources("lua")
    def git(*args):
        return subprocess.check_output(["git", "-C", WORK/"lua", *args])
    if subprocess.run(["git", "-C", WORK/"lua", "cat-file", "-e", TIP+"~5"],
                      stderr=subprocess.DEVNULL).returncode:
        git("fetch", "--deepen=100", "origin", "refs/tags/v5.4.7")
    commits = git("rev-list", "-6", "--first-parent", TIP).decode().splitlines()[::-1]
    if len(commits) != 6:
        raise ValueError("Incomplete history")
    for rev in commits:
        paths = git("ls-tree", "--name-only", rev).decode().splitlines()
        inputs = {p: git("show", rev+":"+p) for p in paths
                  if p.endswith((".c", ".h")) and p not in ("onelua.c", "ltests.c")}
        yield rev, inputs, {p: git("show", rev+":testes/"+p) for p in TESTS}


def trial(root, env, inputs, cache):
    def test(script):
        then = clock()
        result = subprocess.run(["./program", script], cwd=root, env=env, capture_output=True,
                                timeout=60)
        elapsed = clock()-then
        if result.returncode or not result.stdout.strip().lower().endswith(b"ok") or result.stderr:
            raise RuntimeError((script, result.stdout[-300:], result.stderr[-500:]))
        return elapsed, result.stdout

    program = root/"program"
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = process_time_ns()
    start = clock()
    hit = False
    if cache is not None:
        key, old = cache.lookup("fixed-lua", root, [*inputs, "build.ninja"])
        if old is not None:
            if program.is_symlink() or not program.exists() or program.read_bytes() != old:
                raise ValueError("Unexpected artifact drift")
            hit = True
    scanned = clock()
    if not hit:
        proc = subprocess.run(["ninja", "-j4", "program"], cwd=root, env=env,
                              capture_output=True, timeout=180, check=True)
    binary = old if hit else program.read_bytes()
    built = clock()
    with ThreadPoolExecutor(max_workers=3) as executor:
        results = list(executor.map(test, TESTS))
    tested = clock()
    if cache is not None and not hit:
        cache.admit(key, binary)
    end = clock()
    parent = process_time_ns()-cpu
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    count = 0 if hit else len(re.findall(rb"(?m)^D9ACTION ", proc.stdout))
    actions = {}
    if count:
        for line in (root/".ninja_log").read_text().splitlines()[-count:]:
            a, b, _, path, *_ = line.split("\t")
            actions[path] = int(b)-int(a)
        if len(actions) != count:
            raise ValueError("Incomplete log")
    return dict(wall=end-start, scan=scanned-start, build=built-scanned, test=tested-built,
                admit=end-tested, hit=hit, parent_cpu_ns=parent, actions_ms=actions,
                child_user_s=after.ru_utime-usage.ru_utime, child_system_s=after.ru_stime-usage.ru_stime,
                scripts_ns={k: r[0] for k,r in zip(TESTS, results)}), (binary, *(r[1] for r in results))


def run():
    data = list(snapshots())
    rng = Random(2032)
    rows = []
    for b in range(5):
        with TemporaryDirectory(dir=WORK) as tmp:
            cache = Artifacts(1)
            previous = None
            for rev, inputs, tests in data:
                if previous is not None and set(previous) != set(inputs):
                    raise ValueError("Input inventory changed")
                methods = list(METHODS)
                rng.shuffle(methods)
                runs, evidence = {}, {}
                for m in methods:
                    root = Path(tmp)/m
                    root.mkdir(exist_ok=True)
                    env = dict(os.environ, NINJA_STATUS="D9ACTION %f/%t ", CCACHE_DIR=str(root/"cache"),
                               CCACHE_CONFIGPATH=str(root/"empty.conf"))
                    (root/"empty.conf").touch()
                    prepare(root, inputs, "lua.c", "cold", m)
                    for script, content in tests.items():
                        (root/script).write_bytes(content)
                    runs[m], evidence[m] = trial(root, env, inputs, cache if m=="overlay" else None)
                if len(set(evidence.values())) != 1:
                    raise ValueError("Artifact or test divergence")
                digests = [sha256(blob).hexdigest() for blob in evidence["ninja"]]
                edits = sorted(k for k in inputs if previous is None or inputs[k]!=previous[k])
                rows.append(dict(block=b, rev=rev, changes=edits, digests=digests, runs=runs))
                previous = inputs
                print(b, rev[:7], flush=True)
    return rows


if __name__ == "__main__":
    rows = run()
    with Path(sys.argv[1]).open("x") as out:
        json.dump(rows, out, indent=2)
        out.write("\n")
