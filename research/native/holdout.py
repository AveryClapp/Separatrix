"""D13. Test profile transfer on two new projects and compare a static alternative."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import shlex
import subprocess
import sys
from tempfile import TemporaryDirectory

from .order import build
from .run import HERE, WORK, prepare

PROJECTS = json.loads((HERE/"holdout.json").read_text())
METHODS = ("ninja", "informed", "lexical", "size", "longest")


def snapshot(name, version):
    spec = PROJECTS[name]
    tag, rev = spec[version]
    repo = WORK / (name + ("-prior" if version == "prior" else ""))
    if not repo.exists():
        subprocess.run(["git", "clone", "-q", "--depth=1", "--branch", tag,
                        "--no-checkout", "https://github.com/"+spec["repo"]+".git", repo], check=True)
    def git(*args):
        return subprocess.check_output(["git", "-C", repo, *args])
    if git("rev-parse", "HEAD").decode().strip() != rev:
        raise ValueError("Unexpected release")
    paths = git("ls-tree", "-r", "--name-only", rev).decode().splitlines()
    def read(path):
        return git("show", rev+":"+path)
    if name == "yaml":
        inputs = {Path(f).name: read(f) for f in paths if
                  (f.startswith("src/") and f.endswith((".h", ".c"))) or
                  f in ("include/yaml.h", "tests/run-parser.c")}
        inputs["input.yaml"] = b"build:\n  jobs: [parse, emit]\n  parallel: true\n"
        flags = [f'-DYAML_VERSION_STRING="{tag}"', *[f"-DYAML_VERSION_{k}={v}"
                 for k, v in zip(("MAJOR", "MINOR", "PATCH"), tag.split("."))]]
        return inputs, flags, [], ["input.yaml"]
    inputs = {f: read(f) for f in paths if "/" not in f and f.startswith("png")
              and f.endswith((".h", ".c"))}
    inputs["pnglibconf.h"] = read("scripts/pnglibconf.h.prebuilt")
    inputs["pngtest.png"] = read("pngtest.png")
    return inputs, ["-DPNG_ARM_NEON_OPT=0"], ["-lz"], []


def oracle(root, result):
    if (root/"input.yaml").exists():
        if b"SUCCESS" not in result.stdout or b"FAILURE" in result.stdout:
            raise ValueError("YAML parse failed")
        return b""
    output = (root/"pngout.png").read_bytes()
    if b"libpng passes test" not in result.stdout+result.stderr or not output.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("PNG round trip failed")
    return output


def configure(root, spec):
    inputs, flags, libs, args = spec
    prepare(root, inputs, "", "cold", "ninja")
    graph = root/"build.ninja"
    graph.write_text(graph.read_text().replace("-I. ", "-I. "+shlex.join(flags)+" ")
                     .replace("clang $in -o", "clang $in "+shlex.join(libs)+" -o"))
    return dict(flags=flags, libs=libs, args=args, oracle=oracle)


def trial(root, name, spec, method, log=None):
    options = configure(root, spec)
    if log is not None:
        (root/".ninja_log").write_bytes(log)
    return build(root, name, method, None, **options)


def measure():
    rng = Random(2036)
    WORK.mkdir(parents=True, exist_ok=True)
    rows = []
    for name in PROJECTS:
        prior, target = (snapshot(name, version) for version in ("prior", "target"))
        sizes = {p[:-2]+".o": len(v) for p,v in target[0].items() if p.endswith(".c")}
        expected = None
        for block in range(7):
            with TemporaryDirectory(dir=WORK) as tmp:
                calibration, _ = trial(Path(tmp), name, prior, "ninja")
                log = (Path(tmp)/".ninja_log").read_bytes()
            methods = list(METHODS)
            rng.shuffle(methods)
            runs = {}
            for method in methods:
                with TemporaryDirectory(dir=WORK) as tmp:
                    runs[method], outputs = trial(Path(tmp), name, target, method,
                                                  log if method in ("longest", "informed") else None)
                    if expected is None:
                        expected = outputs
                    if expected != outputs:
                        raise ValueError(f"Evidence drift in {name}/{block}/{method}")
            rows.append(dict(project=name, block=block, calibration=calibration, sizes=sizes,
                             digests=[sha256(x).hexdigest() for x in expected], runs=runs))
            print(name, block, flush=True)
    return rows


if __name__ == "__main__":
    data = measure()
    with Path(sys.argv[1]).open("x") as out:
        json.dump(data, out, indent=2)
        out.write("\n")
