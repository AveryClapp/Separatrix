"""LLVM-backed revision tests. Build Separatrix and select matching Clang first."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless

from separatrix.revisions.__main__ import markdown, report
from separatrix.revisions.collect import ROOT, collect

SOURCE = ROOT / "research/revisions/pipeline.c"
PAIRS = json.loads((SOURCE.parent / "pairs.json").read_text())


@skipUnless((ROOT / "build/separatrix").exists(), "needs built analyzer")
class RevisionCLI(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.head = Path(folder.name) / "head.c"

    def test_boundary_and_plan_agree(self):
        self.head.write_text(SOURCE.read_text().replace("x < 5)", "x < 6)"))
        plan = report(SOURCE, self.head, PAIRS, plan_only=True, experimental_cut=True)
        self.assertNotIn("output_changes", plan)
        full = report(SOURCE, self.head, PAIRS, experimental_cut=True)
        self.assertEqual(plan["plan"], full["plan"])
        self.assertEqual(sorted(full["plan"]["order"]), list(range(len(PAIRS))))
        self.assertEqual(full["plan"]["changed"], ["decide0"])
        self.assertEqual(full["plan"]["region"], ["adjust0", "decide0"])
        self.assertEqual(full["output_changes"], [4, 5])
        self.assertGreater(full["functions"][0]["absolute"], 0)
        self.assertIn("2 pairs changed stdout", markdown(full))

    def test_plan_never_runs_head_and_failures_are_not_zero(self):
        self.head.write_text(SOURCE.read_text().replace("return 0;", "return 7;"))
        self.assertEqual(report(SOURCE, self.head, PAIRS[:1], plan_only=True)["mode"], "plan")
        with self.assertRaises(subprocess.CalledProcessError):
            report(SOURCE, self.head, PAIRS[:1])

    def test_cpp_value_change_without_trajectory_change(self):
        source = self.head.with_name("base.cpp")
        source.write_text('extern "C" int puts(const char*);\nint main(){puts("a"); return 0;}')
        head = source.with_name("head.cpp")
        head.write_text(source.read_text().replace('"a"', '"b"'))
        result = report(source, head, PAIRS[:1])
        self.assertEqual(result["output_changes"], [0])
        self.assertEqual(result["functions"][0]["absolute"], 0)
        self.assertEqual(result["plan"]["policy"], "input")

    def test_malformed_pairs_rejected_before_execution(self):
        for invalid in ([], ["ab"], [[1, 2]], [["a", "b\0"]]):
            with self.assertRaises(ValueError):
                collect(SOURCE, invalid)
