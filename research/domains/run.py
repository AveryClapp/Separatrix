"""Exercise deterministic filters under held-out path-change projections."""
from hashlib import sha256
import json
from pathlib import Path
import platform
from random import Random
import sys
from time import perf_counter_ns as clock

from separatrix.accelerate import Accelerator, Filter

HERE = Path(__file__).parent
NAMES = ("sql", "json", "xml", "compression", "sort", "text", "graph", "calendar",
         "integration", "image", "regex", "arithmetic")


def task(name, v):
    def job(args, text):
        return Filter(tuple(args), text.encode() if isinstance(text, str) else text, "fixed-block")
    n = 1000 + v
    if name == "sql":
        return job(["sqlite3", "-batch", ":memory:"], f"WITH RECURSIVE t(x) AS (VALUES(1) UNION ALL SELECT x+1 FROM t WHERE x<{n}) SELECT x%9,sum(x) FROM t GROUP BY x%9;\n")
    if name == "json":
        return job(["jq", "-c", "map(. * .) | add"], json.dumps(list(range(n))))
    if name == "xml":
        return job(["xmllint", "--xpath", "sum(/data/n)", "-"], "<data>" + f"<n>{v+1}</n>"*500 + "</data>")
    if name == "compression":
        return job(["gzip", "-nc"], f"{v} sample record\n"*4096)
    if name == "sort":
        return job(["sort", "-n"], "".join(f"{x}\n" for x in range(n, 0, -1)))
    if name == "text":
        return job(["awk", "{s += $2} END {print s}"], f"sample {v+1}\n"*1024)
    if name == "graph":
        js = """let n=+require('fs').readFileSync(0,'utf8'), q=[0], seen=new Set(q);
        for(const i of q) for(const j of [i+1,i+7]) if(j<n&&!seen.has(j)){
          seen.add(j); q.push(j) } console.log(seen.size)"""
        return job(["node", "-e", js], str(n))
    if name == "calendar":
        return job(["ruby", "-rdate", "-e", "puts Date.new(2020,1,1)+STDIN.read.to_i"], str(n))
    if name == "integration":
        code = "import sys,math; n=int(sys.stdin.read()); print(sum(math.sin((i+.5)/n) for i in range(n))/n)"
        return job([sys.executable, "-I", "-c", code], str(n))
    if name == "image":
        return job(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pixel_format", "gray",
                    "-video_size", "64x64", "-i", "pipe:0", "-vf", "hflip,negate",
                    "-f", "rawvideo", "pipe:1"], bytes(range(256))*15 + bytes([v])*256)
    if name == "regex":
        return job(["perl", "-ne", 'print if /^keep:/'], f"drop:1\nkeep:{v}\n"*200)
    if name == "arithmetic":
        return job(["bc"], f"scale=40\nsqrt({n})\n")
    raise KeyError(name)


def execute(tasks, cache):
    start = clock()
    outputs, times = {}, {}
    for name, t in tasks.items():
        before = clock()
        result, hit = cache.run(name, t) if cache else (t.run(), False)
        if not hit:
            times[name] = clock() - before
        if result[0] or not result[1] or result[2]:
            raise ValueError((name, result[0], result[2][:500]))
        outputs[name] = result
    return outputs, dict(wall=clock()-start, executed=times)


def replay(masks, rng):
    steps = [(i, m) for i, m in enumerate(masks[100:], 100) if m][:12]
    if len(steps) != 12:
        raise ValueError("Insufficient edits")
    rows = []
    for block in range(3):
        cache = Accelerator()
        versions = [0]*12
        for index, mask in [(-1, 0), *steps, (-2, 0)]:
            versions = [v+((mask >> i) & 1) for i, v in enumerate(versions)]
            tasks = {name: task(name, v) for name, v in zip(NAMES, versions)}
            methods = ["full", "reuse"]
            rng.shuffle(methods)
            runs = {m: execute(tasks, cache if m == "reuse" else None) for m in methods}
            if runs["full"][0] != runs["reuse"][0]:
                raise ValueError("Output drift")
            digests = {k: sha256(v[1]).hexdigest() for k, v in runs["full"][0].items()}
            rows.append(dict(block=block, index=index, mask=mask, digests=digests,
                             runs={m: r[1] for m, r in runs.items()}))
            print(block, index, flush=True)
    return rows


if __name__ == "__main__":
    traces = json.loads((HERE / "traces.json").read_text())
    generator = Random(2029)
    data = {name: replay(spec["masks"], generator) for name, spec in traces.items()}
    with Path(sys.argv[1]).open("x") as out:
        json.dump(dict(platform=platform.system(), arch=platform.machine(), data=data), out, indent=2)
        out.write("\n")
