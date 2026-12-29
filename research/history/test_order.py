import json
from unittest import TestCase
from .benchmark import neighbor_scores, summarize
from .order import POLICIES, additional, functions
from .prepare import HERE


class OrderingTests(TestCase):
    def test_reset_and_remaining_empty(self):
        self.assertEqual(additional([[1, 2], [2, 3], [4, 5], [], [1, 2]]), [0, 2, 1, 4, 3])

    def test_locations_ignored_and_nested_names_align(self):
        code = "class A:\n def outer(self):\n  def inner(): return 1"
        self.assertEqual(functions(code), functions("\n" + code))
        self.assertIn("A.outer.<locals>.inner", functions(code))
        self.assertNotEqual(functions(code), functions(code.replace("1", "2")))

    def test_only_reached_functions_and_one_sided_boundaries(self):
        a = [("x", 1), ("x", 2)]
        b = [("y", 1), ("y", 2)]
        self.assertEqual(neighbor_scores([a, a, b]), [{"x": 0.}, {"x": .5}, {"y": 1.}])

    def test_published_blocks_and_decision(self):
        data = json.loads((HERE / "results.json").read_text())
        for name, case in data["cases"].items():
            with self.subTest(project=name):
                rows = case["observations"]
                self.assertCountEqual(
                    [(r["block"], r["policy"]) for r in rows],
                    [(block, policy) for block in range(7) for policy in POLICIES],
                )
                for row in rows:
                    self.assertTrue(1 <= row["rank"] <= case["tests"])
                    self.assertTrue(0 < row["order_ns"] + row["loop_ns"] <= row["wall_ns"])
        actual = summarize(data["cases"])
        expected = data["summary"]
        self.assertEqual(actual["medians"], expected["medians"])
        self.assertEqual(actual["advance"], expected["advance"])
        for policy, metrics in actual["ratios"].items():
            for metric, values in metrics.items():
                for key, value in values.items():
                    self.assertAlmostEqual(value, expected["ratios"][policy][metric][key])
