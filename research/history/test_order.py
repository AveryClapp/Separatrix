from unittest import TestCase
from .benchmark import neighbor_scores
from .order import additional, functions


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
