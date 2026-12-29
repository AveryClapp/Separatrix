"""D8 local serial dispatch of three independent incremental build strategies."""
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
from random import Random
import re
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock, process_time_ns

from separatrix.artifacts import Artifacts

HERE = Path(__file__).parent
WORK = HERE.parents[1] / "build/native"
PROJECTS = json.loads((HERE / "projects.json").read_text())
METHODS = ("ninja", "ccache", "overlay")
STEPS = ("cold", "unchanged", "edit", "revert", "size", "restore", "new", "repeat")
LUA = 'local s=0 for i=1,10000 do s=s+i end assert(s==50005000) print(s)'


def sources(name, prior=None):
    repo, tag, rev, main = PROJECTS[name]
    if prior:
        tag, rev = prior
    path = WORK / (name+'-prior' if prior else name)
    if not path.exists():
        subprocess.run(["git", "clone", "-q", "--depth=1", "--branch", tag, "--no-checkout",
                        "https://github.com/"+repo+".git", path], check=True)
    def git(*args):
        return subprocess.check_output(["git", "-C", path, *args])
    if git("rev-parse", "HEAD").decode().strip() != rev:
        raise ValueError("Unexpected commit")
    prefix = "lib/" if name == "lz4" else ""
    files = git("ls-tree", "-r", "--name-only", rev).decode().splitlines()
    picked = [f for f in files if (f.startswith(prefix) and "/" not in f[len(prefix):]
              and f.endswith((".c", ".h")) and f not in ("ltests.c", "onelua.c")) or f == main]
    return {Path(f).name: git("show", rev+":"+f) for f in picked}


def prepare(root, inputs, main, step, method):
    banner = {"edit": "edit-a", "new": "edit-b", "repeat": "edit-b"}.get(step)
    for path, data in inputs.items():
        if path == main and banner:
            data, count = re.subn(rb"int main *\([^)]*\) *\{", lambda m: m[0] +
                                  b' puts("' + banner.encode() + b'");', data)
            if count != 1:
                raise ValueError("Unexpected main")
        if not (root/path).exists() or (root/path).read_bytes() != data:
            (root/path).write_bytes(data)
    cc = "clang" if method == "ninja" else "ccache clang"
    opt = "-Os" if step == "size" else "-O2"
    graph = ["rule cc", f"  command = {cc} {opt} -DHAVE_UNISTD_H -I. -MMD -MF $out.d -c $in -o $out",
             "  depfile = $out.d", "  deps = gcc", "rule link", "  command = clang $in -o $out"]
    objects = []
    for path in sorted(inputs):
        if path.endswith(".c"):
            obj = path[:-2]+".o"
            objects.append(obj)
            graph.append(f"build {obj}: cc {path}")
    graph.append("build program: link " + " ".join(objects))
    (root/"build.ninja").write_text("\n".join(graph)+"\n")
    return banner


def trial(root, name, inputs, cache, env, banner):
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = process_time_ns()
    start = clock()
    binary = None
    if cache is not None:
        key, binary = cache.lookup(name, root, [*inputs, "build.ninja"])
    scanned = clock()
    hit = binary is not None
    if not hit:
        proc = subprocess.run(["ninja", "-j4", "program"], cwd=root, env=env,
                              capture_output=True, timeout=180)
        if proc.returncode:
            raise RuntimeError(proc.stdout.decode()[-2000:]+proc.stderr.decode()[-500:])
        binary = (root/"program").read_bytes()
    built = clock()
    delivered = root/"delivered"
    delivered.unlink(missing_ok=True)
    delivered.write_bytes(binary)
    delivered.chmod(0o755)
    copied = clock()
    args = ["./delivered"] + (["-e", LUA] if name == "lua" else [])
    result = subprocess.run(args, cwd=root, env=env, capture_output=True, check=True, timeout=30)
    if not result.stdout or result.stderr or result.stdout.startswith(b"edit-") != bool(banner):
        raise ValueError("Invalid program output")
    if banner and not result.stdout.startswith(banner.encode()+b"\n"):
        raise ValueError("Wrong banner")
    tested = clock()
    if cache is not None and not hit:
        cache.admit(key, binary)
    end = clock()
    parent_cpu = process_time_ns() - cpu
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    counters = {key: getattr(after, key)-getattr(usage, key) for key in
                ("ru_utime", "ru_stime", "ru_inblock", "ru_oublock", "ru_minflt", "ru_majflt")}
    count = 0 if hit else len(re.findall(rb"(?m)^D8ACTION ", proc.stdout))
    return dict(wall=end-start, parent_cpu_ns=parent_cpu, children=counters, count=count, scan=scanned-start, build=built-scanned, copy=copied-built,
                test=tested-copied, admit=end-tested, hit=hit), (binary, result.stdout)


def run(isolated=False):
    rng = Random(2033 if isolated else 2031)
    roster = (*METHODS, "plain_overlay") if isolated else METHODS
    reference = {}
    if isolated:
        for r in json.loads((HERE/"results.json").read_text())["rows"]:
            reference[r["project"], r["step"]] = r["binary"], r["stdout"]
    rows = []
    for name, spec in PROJECTS.items():
        inputs = sources(name)
        for block in range(5):
            with TemporaryDirectory(dir=WORK) as tmp:
                overlays = {m: Artifacts() for m in roster if m.endswith("overlay")}
                for step in STEPS:
                    methods = list(roster)
                    rng.shuffle(methods)
                    results, runs = {}, {}
                    for method in methods:
                        base = Path(tmp)/method
                        root = base/("size" if step == "size" else "speed") if isolated else base
                        root.mkdir(parents=True, exist_ok=True)
                        env = dict(os.environ, NINJA_STATUS="D8ACTION %f/%t ", CCACHE_DIR=str(base/"cache"),
                                   CCACHE_CONFIGPATH=str(root/"empty.conf"))
                        (root/"empty.conf").touch()
                        backend = "ninja" if method == "plain_overlay" else method
                        banner = prepare(root, inputs, Path(spec[3]).name, step, backend)
                        cache = overlays.get(method)
                        row, output = trial(root, name, inputs, cache, env, banner)
                        log = (root/".ninja_log").read_text().splitlines()[1:]
                        actions = {}
                        for line in log[len(log)-row["count"]:]:
                            a, b, _, path, *_ = line.split("\t")
                            actions[path] = int(b)-int(a)
                        if len(actions) != row["count"]:
                            raise ValueError("Ninja action count mismatch")
                        runs[method] = dict(row, actions_ms=actions)
                        results[method] = output
                    if len(set(results.values())) != 1:
                        raise ValueError(f"Mismatch {name}/{block}/{step}")
                    exe, stdout = results["ninja"]
                    rows.append(dict(project=name, block=block, step=step, runs=runs,
                                     binary=sha256(exe).hexdigest(), stdout=sha256(stdout).hexdigest()))
                    if isolated and (rows[-1]["binary"], rows[-1]["stdout"]) != reference[name, step]:
                        raise ValueError("D8 artifact mismatch")
                    print(name, block, step, flush=True)
                if isolated:
                    rows[-1]["storage"] = {
                        m: dict(files=sum(p.stat().st_size for p in (Path(tmp)/m).rglob("*") if p.is_file()),
                                artifacts=overlays[m].retained_bytes if m in overlays else 0)
                        for m in roster}
    return rows


if __name__ == "__main__":
    WORK.mkdir(parents=True, exist_ok=True)
    versions = {tool: subprocess.check_output([tool, "--version"], text=True).splitlines()[0]
                for tool in ("clang", "ccache", "ninja")}
    rows = run(isolated=sys.argv[2:] == ["--isolated"])
    with Path(sys.argv[1]).open("x") as out:
        json.dump(dict(machine=platform.machine(), python=platform.python_version(),
                       tools=versions, rows=rows), out, indent=2)
        out.write("\n")
