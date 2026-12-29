import sys
import unittest
from math import log

from separatrix.accelerate import Filter, Accelerator
from .model import entropy, intervals, thermal
from .report import evaluate
from research.speed.partition import optimal


class ReuseTest(unittest.TestCase):
    def test_dependencies_and_failure(self):
        cache = Accelerator()
        for x, label, exitcode, hit in [(b"a", "v1", 0, False), (b"a", "v1", 0, True),
                                           (b"a", "v2", 0, False), (b"b", "v2", 0, False),
                                           (b"b", "v2", 1, False), (b"b", "v2", 1, False),
                                           (b"b", "v2", 0, True)]:
            cmd = (sys.executable, "-c", f"import sys; print(input()); sys.exit({exitcode})")
            result, reused = cache.run("probe", Filter(cmd, x, label))
            self.assertEqual(result, (exitcode, x+b"\n", b""))
            self.assertEqual(reused, hit)


class ModelTest(unittest.TestCase):
    def test_dependence(self):
        self.assertEqual(entropy([0, 0, 3, 3]), 1)
        self.assertEqual(intervals([0, 3], [1, 1])[0, 2], 1)
        self.assertEqual(intervals([0, 3], [1, 1], True)[0, 2], 1.5)

    def test_uniform_layouts(self):
        t = thermal(intervals([0], [1, 2, 3]), 3, 0)
        self.assertEqual(t["bits"], 2)
        self.assertEqual(t["mean"], 0)

    def test_holdout(self):
        for result in evaluate().values():
            for fee, record in result["fees"].items():
                self.assertAlmostEqual(record["ratios"]["oracle"], 1)
                self.assertGreaterEqual(min(record["ratios"].values()), 1-1e-10)
                dist = record["thermal"]
                self.assertLessEqual(dist["mean"] - dist["minimum"], 11*log(2)+1e-10)
                self.assertTrue(0 <= dist["bits"] <= 11.000001)

    def test_optimal(self):
        work = intervals([1, 2, 4], [7, 4, 2])
        for fee in [0, 1, 100]:
            self.assertAlmostEqual(thermal(work, 3, fee)["minimum"], optimal(work, 3, fee)[0])


class PlannerTest(unittest.TestCase):
    def test_live(self):
        from .live_report import summarize
        self.assertEqual(len(list(summarize())), 4)

    def test_gibbs_dp_against_enumeration(self):
        from separatrix.compartments import plan
        from random import Random
        rng = Random(99)
        for n in (1, 2, 5, 12):
            masks = [rng.randrange(1 << n) for _ in range(100)]
            times = [rng.random()*20 for _ in range(n)]
            for independent in (True, False):
                work = intervals(masks, times, independent)
                for fee in (0., 1., 20.):
                    result = plan(masks, times, fee, independent=independent)
                    exact = thermal(work, n, fee)
                    self.assertAlmostEqual(result.cost, exact["minimum"])
                    self.assertAlmostEqual(result.mean_cost, exact["mean"])
                    self.assertAlmostEqual(result.layout_bits, exact["bits"])

    def test_batch_rechecks_whole_group_on_change(self):
        from separatrix.accelerate import Batch
        def command(x):
            return Filter((sys.executable, "-c", "print(input())"), x, "v1")
        b = Batch([2, 3])
        tasks = [command(b"ok")]*3
        self.assertEqual(b.run(tasks)[1], [0, 1, 2])
        self.assertEqual(b.run(tasks)[1], [])
        tasks[1] = command(b"new")
        outputs, executed = b.run(tasks)
        self.assertEqual(outputs[1][1], b"new\n")
        self.assertEqual(executed, [0, 1])
        with self.assertRaises(ValueError):
            b.run(tasks[:2])
