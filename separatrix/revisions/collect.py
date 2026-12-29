"""Build and trace deterministic, single-file C/C++ programs on trusted inputs."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from .measure import measure

ROOT = Path(__file__).resolve().parents[2]


@dataclass
class Campaign:
    """Build-local measurements plus observable outputs kept apart from scores."""
    hashes: dict
    pairs: list
    outputs: list


def fingerprints(ir):
    """Fingerprint Clang's debug-free IR definitions before instrumentation."""
    result = {}
    for match in re.finditer(r'^define [^\n]*?@("[^"\n]+"|[-\w.$]+)\([^\n]*\{\n.*?^\}', ir, re.M | re.S):
        name = match[1].strip('"')
        result[name] = sha256(match[0].encode()).hexdigest()
    return result


def compile_ir(source, directory):
    """Compile a single translation unit without linking or executing it."""
    source = Path(source).resolve()
    compiler = os.getenv("CXX", "clang++") if source.suffix != ".c" else os.getenv("CC", "clang")
    subprocess.run([compiler, "-O0", "-g0", "-S", "-emit-llvm", source, "-o", "target.ll"],
                   cwd=directory, check=True, timeout=90)
    hashes = fingerprints((directory / "target.ll").read_text())
    if not hashes:
        raise ValueError("No supported LLVM definitions")
    return compiler, hashes


def collect(source, corpus, analyzer=ROOT / "build/separatrix", *, order=None):
    """Compile one module. Cache repeated scalar arguments within this run only."""
    if (not isinstance(corpus, list) or not corpus or
            any(not isinstance(p, (list, tuple)) or len(p) != 2 or
                not all(isinstance(x, str) and "\0" not in x for x in p) for p in corpus)):
        raise ValueError("Expected a nonempty list of pairs of string arguments")
    if order is None:
        order = list(range(len(corpus)))
    if sorted(order) != list(range(len(corpus))):
        raise ValueError("Order must cover each pair exactly once")
    with tempfile.TemporaryDirectory(prefix="sep-pair-") as directory:
        tmp = Path(directory)

        def build(*args):
            subprocess.run(args, cwd=tmp, check=True, timeout=90, stdout=subprocess.DEVNULL)

        compiler, hashes = compile_ir(source, tmp)
        build(Path(analyzer).resolve(), "analyze", "target.ll", "-o", "target")
        graph = json.loads((tmp / "target.sepgraph.json").read_text())
        symbols = {n["id"]: n["function"] for n in graph["nodes"]}
        if set(symbols.values()) != set(hashes) or not hashes:
            raise ValueError("Unsupported LLVM function names or missing graph definitions")
        build(os.getenv("CC", "clang"), "-c", ROOT / "separatrix/runtime/sep_rt.c", "-o", "rt.o")
        build(compiler, "target.inst.ll", "rt.o", "-o", "target", "-lm")

        def run(job):
            index, argument = job
            trace = tmp / f"{index}.trace"
            output = subprocess.check_output([tmp / "target", argument], cwd=tmp,
                env=dict(os.environ, SEP_TRACE=str(trace)), timeout=5)
            ids = list(map(int, trace.read_text().split()))
            if not ids or len(ids) >= 8_000_000 or any(i not in symbols for i in ids):
                raise ValueError(f"Incomplete or invalid trace at argument index {index}")
            return argument, (ids, output)

        arguments = dict.fromkeys(x for i in order for x in corpus[i])
        with ThreadPoolExecutor(max_workers=4) as pool:
            records = dict(pool.map(run, enumerate(arguments)))
        return Campaign(hashes,
            [measure(symbols, records[x][0], records[y][0]) for x, y in corpus],
            [(records[x][1], records[y][1]) for x, y in corpus])
