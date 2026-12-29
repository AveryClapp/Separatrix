import json
import tempfile
import unittest
from itertools import combinations
from pathlib import Path

from .goal import NAMES, Runner, fingerprint
from .partition import costs, optimal
from .report import DATA, audit, summarize


class CacheTest(unittest.TestCase):
    def test_mutation_failure_and_recovery(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "file"
            p.write_bytes(b"a")
            cache = Runner("parts")
            tasks = {"p": (p.parent, lambda: (p.read_bytes() == b"a", "output"))}
            for content, executed in [(b"a", True), (b"a", False), (b"b", True),
                                      (b"b", True), (b"a", False)]:
                p.write_bytes(content)
                result, timing = cache.run(tasks)
                self.assertEqual(result["p"][0], content == b"a")
                self.assertEqual("p" in timing["executed"], executed)
            key = fingerprint(p.parent)
            p.rename(p.parent / "other")
            self.assertNotEqual(key, fingerprint(p.parent))
            p.symlink_to("other")
            with self.assertRaises(ValueError):
                fingerprint(p.parent)


class RecordTest(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(DATA.read_text())["rows"]

    def test_verify(self):
        self.assertLess(summarize(self.rows)["cold"]["speed"], 1000)
        self.rows[3]["failed"] = []
        with self.assertRaises(ValueError):
            audit(self.rows)

    def test_dp_against_every_partition(self):
        n = len(NAMES)
        for block in range(5):
            work = costs([r for r in self.rows if r["block"] == block])
            for fee in (0, 8_000_000, 80_000_000, 800_000_000, 8_000_000_000):
                candidates = []
                for k in range(n):
                    for cuts in combinations(range(1, n), k):
                        ends = cuts + (n,)
                        cost = sum(work[i, j] + fee for i, j in zip((0,) + cuts, ends))
                        candidates.append((cost, len(ends), ends))
                value, ends = optimal(work, n, fee)
                self.assertEqual((value, len(ends), ends), min(candidates))


class CommandTest(unittest.TestCase):
    def test_matching_exit_is_insufficient(self):
        from .challenge import compare
        import sys
        baseline = [sys.executable, "-c", "print('pass')"]
        case = {"baseline": baseline, "candidate": [sys.executable, "-c", "print('wrong')"],
                "expected": {"exit": 0, "stdout": "pass\n"}}
        with self.assertRaises(ValueError):
            compare({"probe": case}, Path.cwd())
        with self.assertRaises(ValueError):
            compare({}, Path.cwd())


class SnapshotTest(unittest.TestCase):
    def test_drift(self):
        from .snapshots import Snapshots
        snapshots = Snapshots()
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "test"
            p.write_text("one")
            snapshots(p.parent)
            snapshots.verify()
            p.write_text("two")
            with self.assertRaises(ValueError):
                snapshots.verify()

    def test_snapshot_records(self):
        rows = json.loads(DATA.with_name("snapshots.json").read_text())["rows"]
        self.assertLess(summarize(rows, True)["sequence"]["speed"], 1000)
