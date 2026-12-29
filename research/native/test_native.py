import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from separatrix.artifacts import Artifacts
from .report import audit
from .run import HERE


class ArtifactTests(TestCase):
    def test_content_context_and_lru(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            source = root / "main.c"
            source.write_bytes(b"parent")
            cache = Artifacts(capacity=2)
            def lookup(context="clang"):
                return cache.lookup(context, root, ["main.c"])
            key, result = lookup()
            self.assertIsNone(result)
            cache.admit(key, b"parent executable")
            source.write_bytes(b"edited")
            second, result = lookup()
            self.assertIsNone(result)
            cache.admit(second, b"edited executable")
            source.write_bytes(b"parent")
            self.assertEqual(lookup()[1], b"parent executable")
            other, result = lookup("other compiler")
            self.assertIsNone(result)
            cache.admit(other, b"other")
            source.write_bytes(b"edited")
            self.assertIsNone(lookup()[1])

    def test_reject_missing_and_linked_inputs(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            c = Artifacts()
            (root/"real").write_bytes(b"x")
            (root/"link").symlink_to("real")
            for paths in ([], ["link"], [root/"real"], ["../real"], ["missing"]):
                with self.assertRaises((ValueError, FileNotFoundError)):
                    c.lookup("fixed", root, paths)

    def test_archived_trials(self):
        rows = json.loads((HERE/"results.json").read_text())["rows"]
        audit(rows)
        rows[0]["runs"]["overlay"]["wall"] += 1
        with self.assertRaises(ValueError):
            audit(rows)

    def test_forward_only_history(self):
        from .forward_report import audit as verify
        rows = json.loads((HERE/"history.json").read_text())
        verify(rows)
        rows[1]["runs"]["overlay"]["hit"] = False
        with self.assertRaises(ValueError):
            verify(rows)

    def test_configuration_isolation(self):
        from .config_report import audit as verify
        rows = json.loads((HERE/"configs.json").read_text())["rows"]
        verify(rows)
        rows[6]["runs"]["overlay"]["count"] = 17
        with self.assertRaises(ValueError):
            verify(rows)

    def test_scheduling(self):
        from .order_report import audit as verify
        rows = json.loads((HERE/"order.json").read_text())
        verify(rows)
        rows[0]["runs"]["longest"]["actions"].pop("program")
        with self.assertRaises(ValueError):
            verify(rows)

    def test_profile_transfer(self):
        from .transfer_report import audit as verify
        from separatrix.scheduling import profiles, longest_first
        history = profiles(["# ninja log v7", "0\t9\t0\ta.o\tx", "0\t2\t0\tb.o\ty",
                            "2\t5\t0\ta.o\tz"])
        self.assertEqual(history, {"a.o":3, "b.o":2})
        self.assertEqual(longest_first(["b.o","a.o","new"], history), ["a.o","new","b.o"])
        with self.assertRaises(ValueError):
            longest_first(["a","a"], history)
        rows = json.loads((HERE/"transfer.json").read_text())
        verify(rows)
        rows[0]["digests"] = []
        with self.assertRaises(ValueError):
            verify(rows)

    def test_holdout(self):
        from .holdout_report import audit as verify
        rows = json.loads((HERE/"holdout-results.json").read_text())
        verify(rows)
        rows[0]["runs"]["size"]["actions"].pop("program")
        with self.assertRaises(ValueError):
            verify(rows)

    def test_holdout_oracles(self):
        from types import SimpleNamespace
        from .holdout import oracle
        with TemporaryDirectory() as d:
            root = Path(d)
            (root/"input.yaml").touch()
            with self.assertRaises(ValueError):
                oracle(root, SimpleNamespace(stdout=b"FAILURE (2 events)"))
            (root/"input.yaml").unlink()
            (root/"pngout.png").write_bytes(b"not an image")
            with self.assertRaises(ValueError):
                oracle(root, SimpleNamespace(stdout=b"libpng passes test", stderr=b""))

    def test_ninja_declarations(self):
        from .ninja_order import reorder
        from random import Random
        with TemporaryDirectory() as d:
            root = Path(d)
            for f, n in [("a",1), ("b",4), ("c",4)]:
                (root/(f+".c")).write_bytes(b"x"*n)
            graph = root/"build.ninja"
            original = ["rule cc", "  command = clang -c $in -o $out",
                        "build a.o: cc a.c", "build b.o: cc b.c", "build c.o: cc c.c",
                        "build program: link a.o b.o c.o"]
            graph.write_text("\n".join(original)+"\n")
            self.assertEqual(reorder(root,"size",Random(1)), ["b.c","c.c","a.c"])
            after = graph.read_text().splitlines()
            self.assertEqual(after[:2], original[:2])
            self.assertEqual(after[-1], original[-1])
            self.assertCountEqual(after, original)

    def test_ninja_profiles(self):
        from .ninja_report import audit as verify
        rows = json.loads((HERE/"declarations.json").read_text())
        verify(rows)
        rows[0]["runs"]["size"]["order"].reverse()
        with self.assertRaises(ValueError):
            verify(rows)

    def test_cmake_panel(self):
        from .cmake_report import audit as verify
        data = json.loads((HERE/"cmake-results.json").read_text())
        verify(data)
        data["rows"][0]["steps"]["repeat"]["actions_ms"]["extra.o"] = [0, 1]
        with self.assertRaises(ValueError):
            verify(data)

    def test_cmake_rejects_unknown_template(self):
        from .cmake_panel import declarations
        with self.assertRaises(ValueError):
            declarations("build app: LINK a.o\n")

    def test_parallel_ctest(self):
        from .cmake_report import audit as verify
        data = json.loads((HERE/"parallel.json").read_text())
        verify(data, parallel=True)
        data["digests"].pop()
        with self.assertRaises(ValueError):
            verify(data, parallel=True)
