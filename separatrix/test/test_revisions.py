"""Exact small cases for the revision experiment, with no compiler dependency."""
from itertools import combinations
from random import Random
from unittest import TestCase

from separatrix.revisions.collect import fingerprints
from separatrix.revisions.measure import cut, compare, hit_probability, measure, schedule


class RevisionTests(TestCase):
    def test_minimal_cut_against_exhaustive_search(self):
        rng = Random(42)
        for size in range(1, 8):
            vertices = set(range(size))
            for _ in range(15):
                edges = {e: rng.randrange(4) for e in combinations(sorted(vertices), 2)}
                def energy(s):
                    return 2 * len(s) + sum(w for (a, b), w in edges.items() if (a in s) != (b in s))
                options = [{0, *v} for k in range(size) for v in combinations(range(1, size), k)]
                optimum = min(map(energy, options))
                smallest = set.intersection(*(s for s in options if energy(s) == optimum))
                self.assertEqual(cut(vertices, edges, {0}, cost=2), smallest)

    def test_alignment_and_cancellation(self):
        a = measure({1: 'f', 2: 'f'}, [1, 2], [1, 2])
        b = measure({7: 'f', 8: 'g'}, [7, 8], [7, 7])
        row = compare([a, b], [b, a], {'f'})[0]
        self.assertEqual(row['signed'], 0)
        self.assertEqual(row['absolute'], 1)
        self.assertEqual(compare([a], [a], {'f'})[0]['interval'], [0, 0])
        self.assertEqual(schedule([b], {'f'})[0], {'f', 'g'})

    def test_fractional_tie_at_budget(self):
        self.assertAlmostEqual(hit_probability([2, 1, 1, 1], [False, True, False, False], 2), 1/3)
        self.assertEqual(hit_probability([2, 1], [True, False], 1), 1)
        self.assertEqual(hit_probability([2, 1], [False, True], 1), 0)

    def test_definition_local_hashes(self):
        ir = 'define i32 @f() {\n ret i32 1\n}\ndefine i32 @g() {\n ret i32 2\n}'
        a, b = fingerprints(ir), fingerprints(ir.replace('i32 2', 'i32 3'))
        self.assertEqual(a['f'], b['f'])
        self.assertNotEqual(a['g'], b['g'])
