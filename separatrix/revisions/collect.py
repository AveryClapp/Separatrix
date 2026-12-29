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


def collect(source, corpus, analyzer=ROOT / "build/separatrix"):
    """Compile one module. Cache repeated scalar arguments within this run only."""
    source = Path(source).resolve()
    if not corpus or any(len(p) != 2 or not all(isinstance(x, str) for x in p) for p in corpus):
        raise ValueError("Expected a nonempty list of pairs of string arguments")
    compiler = os.getenv("CXX", "clang++") if source.suffix != ".c" else os.getenv("CC", "clang")
    with tempfile.TemporaryDirectory(prefix="sep-pair-") as directory:
        tmp = Path(directory)

        def build(*args):
            subprocess.run(args, cwd=tmp, check=True, timeout=90, stdout=subprocess.DEVNULL)

        build(compiler, "-O0", "-g0", "-S", "-emit-llvm", source, "-o", "target.ll")
        hashes = fingerprints((tmp / "target.ll").read_text())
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

        arguments = dict.fromkeys(x for pair in corpus for x in pair)
        with ThreadPoolExecutor(max_workers=4) as pool:
            records = dict(pool.map(run, enumerate(arguments)))
        return Campaign(hashes,
            [measure(symbols, records[x][0], records[y][0]) for x, y in corpus],
            [(records[x][1], records[y][1]) for x, y in corpus])
