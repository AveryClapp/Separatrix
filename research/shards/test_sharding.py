from itertools import product
from random import Random
from unittest import TestCase

from separatrix.sharding import POLICIES, schedule


def objective(placement, tasks, setup, workers):
    loads = [0] * workers
    seen = set()
    for w, (suite, cost) in zip(placement, tasks):
        loads[w] += cost
        if (suite, w) not in seen:
            loads[w] += setup[suite]
            seen.add((suite, w))
    return max(loads)


class PlannerTest(TestCase):
    def test_exhaustive(self):
        rng = Random(224)
        for _ in range(100):
            n, workers = rng.randint(1, 7), rng.randint(1, 3)
            tasks = [(rng.choice("abc"), rng.randrange(10)) for _ in range(n)]
            setup = {s: rng.randrange(15) for s in "abc"}
            optimum = min(
                objective(p, tasks, setup, workers)
                for p in product(range(workers), repeat=n)
            )
            for policy in (*POLICIES, "hybrid"):
                result = schedule(tasks, setup, workers, policy)
                placement = [None] * n
                for w, shard in enumerate(result["shards"]):
                    for i in shard:
                        self.assertIsNone(placement[i])
                        placement[i] = w
                self.assertNotIn(None, placement)
                self.assertEqual(
                    result["makespan"], objective(placement, tasks, setup, workers)
                )
                self.assertLessEqual(result["lower_bound"], optimum)
                if policy == "exact":
                    self.assertTrue(result["optimal"])
                    self.assertEqual(result["makespan"], optimum)

    def test_budget(self):
        tasks = [("x", k) for k in (8, 7, 6, 5, 4)]
        truncated = schedule(tasks, {"x": 10}, 2, limit=0)
        self.assertFalse(truncated["optimal"])
        self.assertEqual(schedule(tasks, {"x": 10}, 2)["makespan"], 25)
        self.assertGreaterEqual(truncated["makespan"], 25)
        for bad in (-1, 0.5, True):
            with self.assertRaises(ValueError):
                schedule([("x", bad)], {"x": 0}, 2)

    def test_archive(self):
        import json

        from .report import HERE, audit

        for name, transfer in (("results.json", False), ("transfer.json", True)):
            data = json.loads((HERE / name).read_text())
            audit(data, transfer)
            data["rows"][0]["runs"]["exact"]["workers"][0]["runs"][0]["calls"] += 1
            with self.assertRaises(ValueError):
                audit(data, transfer)

    def test_balanced_segments(self):
        from itertools import combinations

        from separatrix.sharding import balanced_ends

        rng = Random(712)
        for n in range(1, 10):
            for k in range(1, n + 1):
                for costs in ([0] * n, [rng.randrange(10) for _ in range(n)]):

                    def peak(ends, costs=costs):
                        return max(sum(costs[i:j]) for i, j in zip([0] + ends, ends))

                    expected = min(
                        peak([*cuts, n]) for cuts in combinations(range(1, n), k - 1)
                    )
                    cuts = balanced_ends(costs, k)
                    self.assertEqual(len(set(cuts)), k)
                    self.assertEqual(cuts[-1], n)
                    self.assertEqual(peak(cuts), expected)

    def test_segments_archive(self):
        import io
        import json
        from contextlib import redirect_stdout

        from .segments_report import HERE, render

        for name, table, control in (
            ("segments", "SEGMENTS", False),
            ("control", "PLACEMENT", True),
        ):
            data = json.loads((HERE / f"{name}.json").read_text())
            with redirect_stdout(io.StringIO()) as report:
                render(data, control)
            self.assertEqual(report.getvalue(), (HERE / f"{table}.md").read_text())
            data["rows"][0]["balanced"]["ends"]["more"][0] += 1
            with self.assertRaises(ValueError):
                render(data, control)

    def test_variability_archive(self):
        import io
        import json
        from contextlib import redirect_stdout

        from .variability_report import HERE, audit, render

        data = json.loads((HERE / "variability.json").read_text())
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "TENACITY.md").read_text())
        runs = data["rows"][0]["runs"]["new"]["runs"]
        failing = next(r for r in runs if r["failure_ns"] is not None)
        failing["failure_ns"] = None
        with self.assertRaisesRegex(ValueError, "Missing failure"):
            audit(data)

    def test_scenario_energy(self):
        from .large.run import scenario

        # The two largest tasks peak in disjoint profiles. The third
        # overlaps the first and should share a worker with the second.
        self.assertEqual(scenario([[10, 1, 8], [0, 9, 0]], 2), [[0], [1, 2]])
        rng = Random(2047)
        for _ in range(20):
            samples = [[rng.randrange(20) for _ in range(15)] for _ in range(3)]
            vectors = list(zip(*samples))
            expected = [[], [], []]
            for i in sorted(range(len(vectors)), key=lambda j, v=vectors: -max(v[j])):
                energies = []
                for shard in expected:
                    before = [sum(s[j] for j in shard) for s in samples]
                    energies.append(
                        sum((a + b) ** 2 - a**2 for a, b in zip(before, vectors[i]))
                    )
                expected[energies.index(min(energies))].append(i)
            self.assertEqual(scenario(samples, 3), [sorted(s) for s in expected])

    def test_large_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.report import HERE, archived, audit, render

        data = archived()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "RESULTS.md").read_text())
        data["projects"]["numpy"]["rows"][0]["scenario"]["shards"][0].pop()
        with self.assertRaisesRegex(ValueError, "Assignment drift"):
            audit(data)

    def test_release_mapping(self):
        from .large.forward import METHODS, assign

        source = {
            "ids": ["a", "b", "gone", "c"],
            "samples": [
                {
                    "us": [9, 40, 12, 8],
                    "protocol_us": [10, 41, 13, 9],
                    "process_ns": 90000,
                }
                for _ in range(3)
            ],
        }
        target = ["b", "new", "a", "c"]
        for method in METHODS:
            self.assertEqual(assign(source, target, method), [[0], [1], [2, 3]])
        source["samples"][0]["protocol_us"][0] = 100
        self.assertEqual(assign(source, target, "hybrid"), [[0], [1], [2, 3]])
        self.assertEqual(assign(source, target, "protocol")[0][0], 2)

    def test_release_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.forward_report import HERE, audit, read, render

        data = read()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "FORWARD.md").read_text())
        data["numpy"]["target"]["rows"][0]["protocol"]["collect_ns"] = 0
        with self.assertRaisesRegex(ValueError, "Missing stage"):
            audit(data)

    def test_backend_aliases(self):
        from .large.backend import prediction_ids

        prior = ["a[1]", "b", "c[2]", "d[x]"]
        ids = ["a[1]", "a[numpy-1]", "b[numpy]", "c[numpy-2]", "d[other-x]", "new"]
        self.assertEqual(
            prediction_ids(prior, ids),
            ["a[1]", "a[numpy-1]", "b", "c[2]", "d[other-x]", "new"],
        )
        self.assertEqual(prediction_ids(["a"], ["a[numpy]", "a"]), ["a[numpy]", "a"])

    def test_backend_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.backend_report import HERE, archive, render

        rows = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(rows)
        self.assertEqual(report.getvalue(), (HERE / "MATCHED.md").read_text())
        rows[0]["matched"]["shards"][0].pop()
        with self.assertRaisesRegex(ValueError, "Plan drift"):
            render(rows)

    def test_inline_agreement(self):
        from .large.inline import agree

        def reports():
            return [{"shards": [[0], [1], [2]]} for _ in range(3)]

        self.assertEqual(agree(reports(), 3), [[0], [1], [2]])
        drift = reports()
        drift[1]["shards"].reverse()
        with self.assertRaises(ValueError):
            agree(drift, 3)
        with self.assertRaises(ValueError):
            agree(reports(), 4)

    def test_inline_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.inline_report import HERE, audit, read, render

        data = read()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "FFT.md").read_text())
        data["target"]["rows"][0]["matched"]["runs"][1]["plan_ns"] = 0
        with self.assertRaisesRegex(ValueError, "Invalid inline timing"):
            audit(data)

    def test_extended_backend_lookup(self):
        from .large.backend import extended_ids, planner

        prior = ["a[1-numpy]", "b[1]", "b[1-numpy]", "c[1-numpy]"]
        ids = ["a[numpy-1]", "b[numpy-1]", "c[numpy-1]", "c[1-numpy]", "d"]
        self.assertEqual(
            extended_ids(prior, ids),
            ["a[1-numpy]", "b[1]", "c[numpy-1]", "c[1-numpy]", "d"],
        )
        self.assertEqual(planner(None, ids, "cyclic"), [[0, 3], [1, 4], [2]])

    def test_calibration_payback(self):
        from .large.ndimage_report import amortization

        rows = [
            {"cyclic": {"wall_ns": 100}, "candidate": {"wall_ns": t}}
            for t in (90, 80, 99)
        ]
        self.assertEqual(amortization(rows, "candidate", 101), "11")
        self.assertEqual(amortization(rows, "cyclic", 101), "none")

    def test_ndimage_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.ndimage_report import HERE, archive, audit, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "CYCLIC.md").read_text())
        data["target"]["rows"][0]["cyclic"]["shards"][0].pop()
        with self.assertRaisesRegex(ValueError, "Plan drift"):
            audit(data)

    def test_cyclic_history(self):
        from .large.reuse import reconstruct

        job = {
            "shards": [[0, 3], [1, 4], [2]],
            "runs": [{"us": [5, 6]}, {"us": [7, 8]}, {"us": [9]}],
        }
        target = {"ids": list("abcde"), "rows": [{"cyclic": job} for _ in range(3)]}
        history = reconstruct(target)
        self.assertEqual(history["samples"][0]["us"], [5, 7, 9, 6, 8])
        job["runs"][0]["us"].pop()
        with self.assertRaisesRegex(ValueError, "Missing timing"):
            reconstruct(target)

    def test_reuse_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.reuse_report import HERE, audit, recorded, render

        data = recorded()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "HISTORY.md").read_text())
        data["rebuild_ns"] = 0
        with self.assertRaisesRegex(ValueError, "Missing costs"):
            audit(data)

    def test_partial_replica_agreement(self):
        from .large.route import merge

        ids = ["a::1", "a::2", "b::1"]
        routes = {"a": [0, 1], "b": [2]}

        def records():
            return [
                ([0, 1], {"shards": [[0], [1], []]}),
                ([0, 1], {"shards": [[0], [1], []]}),
                ([2], {"shards": [[], [], [0]]}),
            ]

        self.assertEqual(merge(ids, routes, records()), [[0], [1], [2]])
        drift = records()
        drift[1][1]["shards"] = [[1], [0], []]
        with self.assertRaisesRegex(ValueError, "Replica disagreement"):
            merge(ids, routes, drift)
        with self.assertRaisesRegex(ValueError, "Missing coverage"):
            merge(ids, routes, records()[:2])

    def test_route_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.route_report import HERE, archive, audit, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "ROUTING.md").read_text())
        data["rows"][0]["robust"]["routes"].clear()
        with self.assertRaisesRegex(ValueError, "Invalid route"):
            audit(data)

    def test_static_route_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.static_report import HERE, audit, read, render

        data = read()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "STATIC_RESULTS.md").read_text())
        data["rows"][0]["static"]["routes"].clear()
        with self.assertRaisesRegex(ValueError, "Invalid routing record"):
            audit(data)

    def test_file_beam_against_exhaustive(self):
        from itertools import product

        from .large.groupby import beam

        def objective(masks, samples, order):
            loads = [[0] * len(samples) for _ in range(3)]
            for i, mask in zip(order, masks):
                workers = [w for w in range(3) if mask & (1 << w)]
                for w in workers:
                    for j, s in enumerate(samples):
                        loads[w][j] += 6 * (s[i] + 50) // len(workers) + 300
            return max(map(max, loads)), sum(v * v for row in loads for v in row), masks

        rng = Random(2055)
        ids = ["a", "b", "c"]
        for _ in range(10):
            samples = [[rng.randrange(600) for _ in ids] for _ in range(3)]
            source = {"ids": ids, "samples": [{"us": s} for s in samples]}
            order = sorted(range(3), key=lambda i, ss=samples: -max(s[i] for s in ss))
            best = min(
                objective(m, samples, order)
                for m in product(range(1, 8), repeat=3)
                if (m[0] | m[1] | m[2]) == 7
            )
            routes = beam(source, width=343)
            masks = tuple(sum(1 << w for w in routes[ids[i]]) for i in order)
            self.assertEqual(objective(masks, samples, order), best)

    def test_groupby_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.groupby_report import HERE, audit, recorded, render

        data = recorded()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "PANDAS.md").read_text())
        data["target"]["rows"][0]["beam"]["routes"].clear()
        with self.assertRaisesRegex(ValueError, "Invalid route"):
            audit(data)

    def test_overhead_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.overhead_report import HERE, archive, audit, render

        rows = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(rows)
        self.assertEqual(report.getvalue(), (HERE / "PROTOCOL_RESULTS.md").read_text())
        rows[0]["protocol_beam"]["routes"].clear()
        with self.assertRaisesRegex(ValueError, "Invalid route"):
            audit(rows)

    def test_series_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.series_report import HERE, audit, recorded, render

        data = recorded()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "SERIES_RESULTS.md").read_text())
        data["target"]["rows"][1]["bytes"]["sizes"].clear()
        with self.assertRaisesRegex(ValueError, "File size drift"):
            audit(data)

    def test_dependency_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.dependency_report import HERE, archive, audit, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "FEEDBACK.md").read_text())
        runs = data["rows"][0]["median_first"]["runs"]
        next(r for r in runs if r["reports_ns"])["reports_ns"].clear()
        with self.assertRaisesRegex(ValueError, "Failure identity drift"):
            audit(data)

    def test_frame_reassembly(self):
        from .large.frame import rebuild

        def job():
            return {
                "shards": [[0, 3], [2], [1]],
                "runs": [
                    {"us": [5, 6], "protocol_us": [10, 11]},
                    {"us": [7], "protocol_us": [12]},
                    {"us": [8], "protocol_us": [13]},
                ],
            }

        prior = {"ids": list("abcd"), "jobs": [job(), job(), job()]}
        self.assertEqual(rebuild(prior)["samples"][1]["us"], [10, 13, 12, 11])
        prior["jobs"][1]["runs"][0]["us"][0] = 3
        self.assertEqual(rebuild(prior, include_phases=True)["phase_us"], [5, 8, 7, 6])
        self.assertNotIn("phase_us", rebuild(prior))
        prior["jobs"][0]["shards"][1] = [3]
        with self.assertRaisesRegex(ValueError, "Invalid history"):
            rebuild(prior)

    def test_frame_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.frame_report import HERE, audit, recorded, render

        data = recorded()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "FRAME_RESULTS.md").read_text())
        data["source"]["jobs"][0]["runs"][0]["protocol_us"].pop()
        with self.assertRaisesRegex(ValueError, "Incomplete protocol"):
            audit(data)

    def test_intact_search(self):
        from itertools import product

        from .large.groupby import beam

        ids = list("abcdef")
        samples = [[9, 9, 7, 5, 3, 2], [8, 7, 2, 5, 1, 6], [6, 8, 4, 9, 1, 8]]
        source = {"ids": ids, "samples": [{"us": s} for s in samples]}
        routes = beam(source, width=1000, dispatch=0, intact=True)
        self.assertTrue(all(len(v) == 1 for v in routes.values()))

        def peak(owners):
            return max(
                sum(s[i] + 50 for i, w in enumerate(owners) if w == j)
                for s in samples
                for j in range(3)
            )

        expected = min(
            peak(p) for p in product(range(3), repeat=len(ids)) if len(set(p)) == 3
        )
        self.assertEqual(peak([routes[f][0] for f in ids]), expected)

    def test_intact_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.intact_report import HERE, archive, audit, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "INTACT_RESULTS.md").read_text())
        data["rows"][0]["intact"]["routes"].clear()
        with self.assertRaisesRegex(ValueError, "Route drift"):
            audit(data)

    def test_cyclic_replica_predictions(self):
        from .large.replica import contributions, selective
        from .large.route import local_plan, positions

        ids = ["a::1", "a::2", "a::3", "a::4", "b::1", "c::1"]
        source = {
            "ids": ids,
            "samples": [
                {"us": [900, 200, 500, 300, 20, 10]},
                {"us": [700, 600, 300, 800, 30, 40]},
            ],
        }
        for f, indices in positions(ids).items():
            for mask, (predicted, entries) in contributions(source, indices).items():
                workers = [w for w in range(3) if mask & (1 << w)]
                shards = local_plan(
                    None, [ids[i] for i in indices], "static", {f: workers}
                )
                actual = tuple(
                    sum(sample["us"][indices[j]] for j in shard)
                    + (50 * len(indices) if w in workers else 0)
                    for sample in source["samples"]
                    for w, shard in enumerate(shards)
                )
                self.assertEqual(actual, predicted)
                self.assertEqual(entries, len(workers) * len(indices))
        self.assertGreater(len(selective(source)["a"]), 1)

    def test_replica_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.replica_report import HERE, archive, audit, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "LIB.md").read_text())
        data["target"]["rows"][0]["selective"]["routes"].clear()
        with self.assertRaisesRegex(ValueError, "Route drift"):
            audit(data)

    def test_groupby_replication_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.groupby_replay_report import HERE, archive, audit, render

        rows = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(rows)
        self.assertEqual(report.getvalue(), (HERE / "SPLIT.md").read_text())
        rows[0]["selective"]["routes"].clear()
        with self.assertRaisesRegex(ValueError, "Route drift"):
            audit(rows)

    def test_sklearn_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.sklearn_report import HERE, archive, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "SKLEARN_RESULTS.md").read_text())
        data["target"]["rows"][0]["median"]["runs"][0]["us"].pop()
        with self.assertRaises(ValueError):
            render(data)

    def test_one_slow_item_bound(self):
        from .large.replica import contributions, peak_costs, worst_load

        times = [400, 3, 250, 120, 300]
        indices = [0, 1, 2, 3, 4]
        source = {"samples": [{"us": times}]}
        peaks = peak_costs(times, indices)
        for mask, (loads, _) in contributions(source, indices).items():
            workers = [w for w in range(3) if mask & (1 << w)]
            cases = []
            for delayed in indices:
                actual = [50 * len(indices) if w in workers else 0 for w in range(3)]
                for i, t in enumerate(times):
                    actual[workers[i % len(workers)]] += t * (2 if i == delayed else 1)
                cases.append(max(actual))
            self.assertEqual(worst_load(loads, peaks[mask]), max(cases))

    def test_one_profile_isolation(self):
        from .large.shock import ROUTERS

        first = {"us": [600, 900, 220, 123, 1850, 411]}
        source = {
            "ids": [f"{i // 2}.py::test_{i}" for i in range(6)],
            "samples": [first],
        }
        for router in ROUTERS.values():
            expected = router(source)
            self.assertEqual(router({**source, "samples": [first, {}, {}]}), expected)

    def test_shock_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.shock_report import HERE, archive, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "SHOCK_RESULTS.md").read_text())
        data["target"]["rows"][0]["shock"]["shards"][0].pop()
        with self.assertRaisesRegex(ValueError, "Plan drift"):
            render(data)

    def test_pool_affinity_intervention(self):
        from .large.pool import placement

        source = {
            "ids": [f"{f}::case" for f in "abcde"],
            "samples": [
                {"us": [500, 100, 600, 500, 20]},
                {"us": [100, 500, 250, 520, 30]},
            ],
        }
        affinity = ("a", "b")
        together = placement(source, affinity=affinity)
        apart = placement(source, affinity=affinity, apart=True)
        self.assertEqual(together["a"], together["b"])
        self.assertEqual([f for f in together if together[f] != apart[f]], ["a"])
        self.assertEqual({w[0] for w in together.values()}, {0, 1, 2})
        with self.assertRaises(ValueError):
            placement(source, affinity=("a", "z"))
        with self.assertRaises(ValueError):
            placement(source, affinity=("a", "a"))

    def test_robust_file_assignment_preserves_scenario_alignment(self):
        from .large.pool import placement

        source = {
            "ids": [f"{f}::case" for f in "abcd"],
            "samples": [{"us": [1000, 900, 800, 10]}, {"us": [10, 900, 800, 750]}],
        }
        # d's expensive scenario coincides with a's cheap one.
        self.assertEqual(placement(source), {"a": [0], "b": [1], "c": [2], "d": [0]})

    def test_pool_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.pool_report import HERE, archive, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "POOL_RESULTS.md").read_text())
        row = data["target"]["rows"][0]
        row["apart"]["routes"] = row["pool"]["routes"]
        with self.assertRaisesRegex(ValueError, "Route drift"):
            render(data)

    def test_ellipsoid_bound_and_profile_isolation(self):
        from .large.ellipsoid import bound, schedule
        from .large.replica import lpt

        self.assertEqual(bound(900, 300**2 + 400**2), 1025)
        self.assertEqual(bound(900, 300**2 + 400**2, stress=False), 900)
        source = {
            "ids": ["a::1", "a::2", "b::1", "c::1", "d::1", "e::1"],
            "samples": [{"us": [50, 100, 200, 30, 400, 800]}],
        }
        self.assertEqual(schedule(source, stress=False), lpt(source))
        expected = schedule(source)
        source["samples"].append({})
        self.assertEqual(schedule(source), expected)
        source["samples"][0]["us"].pop()
        with self.assertRaises(ValueError):
            schedule(source)

    def test_ellipsoid_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.ellipsoid_report import HERE, archive, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "ELLIPSOID_RESULTS.md").read_text())
        data["target"]["rows"][0]["ellipsoid"]["routes"].clear()
        with self.assertRaisesRegex(ValueError, "Route drift"):
            render(data)

    def test_feedback_replay_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.replay_report import HERE, archive, render, verify

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "REPLAY_RESULTS.md").read_text())
        runs = data["rows"][0]["bytes_first"]["runs"]
        next(r for r in runs if r["reports_ns"])["reports_ns"].pop()
        with self.assertRaisesRegex(ValueError, "Failure identity drift"):
            verify(data)

    def test_cold_proxy_invariance(self):
        from .large.entropy import COLD, features, route

        raw = b"@pytest.mark.parametrize('a',[1,2])\ndef test_one(a): pass\n"
        self.assertEqual(features(raw)[-1], 3)
        self.assertEqual(features(raw, compressed_only=True), features(raw)[:2])
        panel = ("fixture", list("abcde"))
        values = {f: [i, 6 - i, i * i] for i, f in enumerate(panel[1], 1)}
        scaled = {
            f: [v[0] * 20, v[1], v[2] * 100] for f, v in reversed(list(values.items()))
        }
        for method in COLD:
            width = 2 if method == "compressed" else 3
            expected = route({f: v[:width] for f, v in values.items()}, method, panel)
            self.assertEqual(
                route({f: v[:width] for f, v in scaled.items()}, method, panel),
                expected,
            )
            self.assertEqual({ws[0] for ws in expected.values()}, {0, 1, 2})
        with self.assertRaises(ValueError):
            route({**values, "b": [1, 2, 0]}, "minimax", panel)

    def test_minimax_uses_manifest_order_for_equal_files(self):
        from .large.entropy import route

        panel = ("fixture", list("abcde"))
        values = {f: [400, 100, 5] for f in "edcba"}
        self.assertEqual(
            route(values, "minimax", panel),
            {"a": [0], "b": [1], "c": [2], "d": [0], "e": [1]},
        )

    def test_entropy_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.entropy_report import HERE, archive, render, verify

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "ENTROPY_RESULTS.md").read_text())
        features = data["target"]["rows"][1]["compressed"]["features"]
        next(iter(features.values()))[1] += 1
        with self.assertRaisesRegex(ValueError, "Feature drift"):
            verify(data)

    def test_cold_numpy_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.cold_numpy_report import HERE, archive, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(
            report.getvalue(), (HERE / "COLD_NUMPY_RESULTS.md").read_text()
        )
        data["target"]["rows"][0]["blend"]["shards"][0].pop()
        with self.assertRaisesRegex(ValueError, "Plan drift"):
            render(data)

    def test_anchor_residual_assignment(self):
        from .large.anchor import anchor, first, placement

        source = {
            "ids": ["a::1", "a::2", "a::3", "b::1", "c::1", "d::1"],
            "samples": [{"us": [1000, 600, 100, 400, 200, 100]}],
        }
        routes = anchor(source)
        self.assertEqual(routes["a"], [0, 1, 2])
        self.assertEqual(routes["b"], [2])
        self.assertEqual(routes["c"], [2])
        self.assertEqual(routes["d"], [1])
        source["samples"].append({"us": [5, 5, 5, 5000, 5, 5]})
        self.assertEqual(anchor(first(source)), routes)
        self.assertEqual(anchor(source)["b"], [0, 1, 2])
        uniform = {"ids": [f"{i}::x" for i in range(6)], "samples": [{"us": [100] * 6}]}
        self.assertEqual(anchor(uniform), placement(uniform))

    def test_anchor_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.anchor_report import HERE, archive, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "ANCHOR_RESULTS.md").read_text())
        data["target"]["rows"][0]["anchor_one"]["shards"][0].pop()
        with self.assertRaisesRegex(ValueError, "Plan drift"):
            render(data)

    def test_joint_placement_and_new_ids(self):
        from .large.joint import joint
        from .large.route import local_plan

        source = {
            "ids": ["a::p", "a::q", "a::r", "b::x", "c::y"],
            "samples": [{"us": [800, 500, 100, 650, 50]}],
        }
        # Tasks in descending order are p, b, q, r, c (50 us collection per intact file).
        routes, owners = joint(source)
        self.assertEqual(routes, {"a": [0, 1, 2], "b": [1], "c": [2]})
        self.assertEqual(owners, {"a::p": 0, "a::q": 2, "a::r": 2})
        target = ["a::new1", "a::r", "a::new2", "a::p", "b::x", "c::y"]
        self.assertEqual(
            local_plan(owners, target, "joint", routes), [[0, 3], [2, 4], [1, 5]]
        )
        with self.assertRaisesRegex(ValueError, "Invalid owner"):
            local_plan({"a::p": 4}, target, "joint", routes)

    def test_joint_fallback_and_validation(self):
        from .large.joint import joint
        from .large.pool import placement

        source = {
            "ids": [f"{i}::x" for i in range(6)],
            "samples": [{"us": [50] * 6}, {"us": [30] * 6}],
        }
        self.assertEqual(joint(source), (placement(source), {}))
        source["ids"][1] = source["ids"][0]
        with self.assertRaises(ValueError):
            joint(source)

    def test_joint_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.joint_report import HERE, archive, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "JOINT_RESULTS.md").read_text())
        row = data["target"]["rows"][0]
        row["joint"]["shards"] = row["joint_one"]["shards"]
        with self.assertRaisesRegex(ValueError, "Plan drift"):
            render(data)

    def test_geometry_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.geometry_report import HERE, archive, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "GEOMETRY_RESULTS.md").read_text())
        data["target"]["rows"][0]["joint_one"]["routes"].clear()
        with self.assertRaisesRegex(ValueError, "Route drift"):
            render(data)

    def test_queue_policy_and_batch_boundaries(self):
        from .large.dispatch import batches

        previous = {
            "ids": ["a", "b", "c", "d"],
            "samples": [{"us": [20000, 150, 250, 30000]}],
        }
        ids = ["a", "x", "c", "b", "y", "d"]
        self.assertEqual(
            batches(previous, ids, "novelty"), [[1], [4], [5], [0], [2, 3]]
        )
        self.assertEqual(
            batches(previous, ids, "duration"), [[5], [0], [1], [4], [2, 3]]
        )
        self.assertEqual(
            batches(None, list(range(10)), "fifo"), [list(range(8)), [8, 9]]
        )

    def test_queue_claims_and_order(self):
        from .large.dispatch import replay

        plan = [[2], [0, 1], [4], [3]]
        runs = [
            {"claims": c, "plan_ns": 1, "process_ns": 10, "dispatch_ns": 2}
            for c in ([1], [0, 3], [2])
        ]
        self.assertEqual(replay(plan, [1, 0, 2, 1], runs), [[0, 1], [2, 3], [4]])
        with self.assertRaisesRegex(ValueError, "ownership"):
            replay(plan, [1, 0, 2], runs)
        runs[1]["claims"].reverse()
        with self.assertRaisesRegex(ValueError, "Claim drift"):
            replay(plan, [1, 0, 2, 1], runs)

    def test_scipy_queue_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.queue_report import HERE, archive, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "QUEUE_RESULTS.md").read_text())
        trace = data["target"]["rows"][0]["novelty"]["trace"]
        trace[0] = (trace[0] + 1) % 3
        with self.assertRaisesRegex(ValueError, "Claim drift"):
            render(data)

    def test_sklearn_queue_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.queue_sklearn_report import HERE, archive, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(
            report.getvalue(), (HERE / "QUEUE_SKLEARN_RESULTS.md").read_text()
        )
        data["target"]["rows"][0]["fifo"]["runs"][0]["dispatch_ns"] = 0
        with self.assertRaisesRegex(ValueError, "Claim drift"):
            render(data)

    def test_parameter_queue_preserves_novelty_order(self):
        from .large.dispatch import batches

        source = {"ids": ["known", "other"], "samples": [{"us": [10, 30000]}]}
        ids = [
            "known",
            *(f"a.py::C::test_x[{i}]" for i in range(10)),
            "b.py::C::test_x[0]",
            "other",
            "a.py::C::test_x[10]",
        ]
        novelty = batches(source, ids, "novelty")
        family = batches(source, ids, "family")
        self.assertEqual(family, [list(range(1, 9)), [9, 10], [11], [13], [12], [0]])
        self.assertEqual(
            [i for batch in novelty for i in batch],
            [i for batch in family for i in batch],
        )
        self.assertEqual(family[-2:], novelty[-2:])
        self.assertEqual(
            batches(source, source["ids"], "family"),
            batches(source, source["ids"], "novelty"),
        )

    def test_family_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.family_report import HERE, archive, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "FAMILY_RESULTS.md").read_text())
        data["target"]["rows"][0]["family"]["trace"].pop()
        with self.assertRaisesRegex(ValueError, "Invalid ownership log"):
            render(data)

    def test_family_transfer_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.family_report import HERE, archive, render

        data = archive(scipy=True)
        with redirect_stdout(io.StringIO()) as report:
            render(data, scipy=True)
        self.assertEqual(
            report.getvalue(), (HERE / "FAMILY_SCIPY_RESULTS.md").read_text()
        )
        data["target"]["rows"][0]["family"]["runs"][0]["claims"].pop()
        with self.assertRaisesRegex(ValueError, "Claim drift"):
            render(data, scipy=True)

    def test_shared_file_uses_divisible_work(self):
        from .large.reserve import routing, shared_file

        source = {
            "ids": ["a::x", "a::y", "b::x", "b::y", "c::x", "d::x"],
            "samples": [
                {"us": [5000, 600, 900, 400, 7000, 200]},
                {"us": [9000, 1, 900, 400, 3000, 200]},
            ],
        }
        self.assertEqual(shared_file(routing(source, "reserve_one")), "a")
        self.assertEqual(shared_file(routing(source, "reserve")), "b")

    def test_partial_queue_local_coordinates(self):
        from .large.dispatch import partition
        from .large.reserve import reconstruct, reserve

        ids = ["a::x", "b::x", "b::y", "c::x", "d::x"]
        source = {"ids": ids, "samples": [{"us": [200, 60000, 40000, 300, 100]}]}
        routes = reserve(source)
        self.assertEqual(routes, {"a": [1], "b": [0, 1, 2], "c": [0], "d": [2]})
        target = ["a::x", "b::x", "b::new", "b::y", "c::x", "d::x"]
        self.assertEqual(partition(source, target, "b"), ([0, 4, 5], [[2], [1], [3]]))
        self.assertEqual(partition(source, target[1:5], "b"), ([3], [[1], [0], [2]]))
        job = {
            "routes": routes,
            "route_ns": 1,
            "publish_ns": 2,
            "trace": [2, 1, 2],
            "runs": [
                {"claims": c, "dispatch_ns": 2, "process_ns": 10, "plan_ns": 1}
                for c in ([], [1], [0, 2])
            ],
        }
        self.assertEqual(
            reconstruct(source, target, job, method="reserve"), [[4], [0, 1], [5, 2, 3]]
        )
        with self.assertRaisesRegex(ValueError, "Missing shared file"):
            partition(source, ["a::x"], "b")

    def test_reserve_scipy_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.reserve_report import HERE, archive, render

        data = archive("scipy")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "scipy")
        self.assertEqual(report.getvalue(), (HERE / "RESERVE_SCIPY.md").read_text())
        data["target"]["rows"][0]["reserve"]["routes"].clear()
        with self.assertRaisesRegex(ValueError, "Reserve route drift"):
            render(data, "scipy")

    def test_reserve_numpy_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.reserve_report import HERE, archive, render

        data = archive("numpy")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "numpy")
        self.assertEqual(report.getvalue(), (HERE / "RESERVE_NUMPY.md").read_text())
        data["target"]["rows"][0]["reserve_one"]["trace"].pop()
        with self.assertRaisesRegex(ValueError, "Invalid ownership log"):
            render(data, "numpy")

    def test_partial_feedback_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.reserve_feedback_report import HERE, archive, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "RESERVE_FEEDBACK.md").read_text())
        runs = data["rows"][0]["reserve_first"]["runs"]
        next(r for r in runs if r["reports_ns"])["reports_ns"].pop()
        with self.assertRaisesRegex(ValueError, "Failure identity drift"):
            render(data)

    def test_cold_reserve_threshold_and_cap(self):
        from .large.slack import route

        # Uniform 7-file panel leaves 2/7 on each worker after sharing one.
        for n, expected in [(7, 1), (8, 2), (9, 3), (12, 3), (4, 1)]:
            names = [str(i) for i in range(n)]
            values = {f: [100, 40, 2] for f in reversed(names)}
            panel = ("pandas", names)
            routes = route(values, "slack", panel)
            self.assertEqual([f for f in names if len(routes[f]) > 1], names[:expected])
            self.assertEqual(
                sum(len(v) > 1 for v in route(values, "single", panel).values()), 1
            )
            self.assertEqual({v[0] for v in routes.values() if len(v) == 1}, {0, 1, 2})

    def test_cold_partition_across_files(self):
        from .large.dispatch import partition

        ids = ["a::x", "b::x", "c::x", *(f"d::{i}" for i in range(8))]
        private, plan = partition(None, ids, ["d", "b"])
        self.assertEqual(private, [0, 2])
        self.assertEqual(plan, [[1, *range(3, 10)], [10]])
        with self.assertRaisesRegex(ValueError, "Missing shared file"):
            partition(None, ids, ["a", "missing"])

    def test_cold_array_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.slack_report import HERE, archive, render, verify

        data = archive("array")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "array")
        self.assertEqual(report.getvalue(), (HERE / "SLACK_ARRAY.md").read_text())
        data["target"]["rows"][0]["slack"]["trace"].pop()
        with self.assertRaisesRegex(ValueError, "Invalid ownership log"):
            verify(data, "array")

    def test_cold_window_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.slack_report import HERE, archive, render, verify

        data = archive("window")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "window")
        self.assertEqual(report.getvalue(), (HERE / "SLACK_WINDOW.md").read_text())
        next(iter(data["target"]["rows"][0]["single"]["features"].values()))[1] += 1
        with self.assertRaisesRegex(ValueError, "Feature drift"):
            verify(data, "window")

    def test_priced_stress_matches_exhaustive_shocks(self):
        from .large.slack import stress

        weights = {"a": [30, 15, 5], "b": [12, 25, 7], "c": [4, 5, 25], "d": [3, 4, 12]}
        routes = {"a": [0, 1, 2], "b": [0], "c": [1], "d": [2]}
        for owners in [[0], [0, 1, 2]]:
            routes["a"] = owners
            scores = []
            for c in range(3):
                for shock in [None, *weights]:
                    work = {
                        f: v[c] * (3 if f == shock else 1) for f, v in weights.items()
                    }
                    peak = max(
                        sum(t for f, t in work.items() if routes[f] == [w])
                        for w in range(3)
                    )
                    extra = sum(v[c] for f, v in weights.items() if len(routes[f]) == 3)
                    scores.append(max(12 * peak, 4 * sum(work.values())) + 3 * extra)
            self.assertEqual(stress(weights, routes), max(scores))

    def test_priced_can_decline_replication(self):
        from .large.slack import route

        values = {
            "a": [3, 18, 2],
            "b": [16, 7, 5],
            "c": [19, 15, 19],
            "d": [15, 10, 18],
        }
        panel = ("sample", list(values))
        self.assertTrue(
            all(len(w) == 1 for w in route(values, "priced", panel).values())
        )
        for n in (7, 8, 9):
            values = {str(i): [100, 12, 1] for i in range(n)}
            chosen = route(values, "priced", ("sample", list(values)))
            self.assertEqual(sum(len(w) == 3 for w in chosen.values()), n - 6)

    def test_priced_conversion_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.slack_report import HERE, archive, render, verify

        data = archive("conversion")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "conversion")
        self.assertEqual(report.getvalue(), (HERE / "SLACK_CONVERSION.md").read_text())
        row = data["target"]["rows"][0]
        self.assertEqual(row["priced"]["routes"], row["single"]["routes"])
        row["priced"]["route_ns"] = row["priced"]["publish_ns"]
        with self.assertRaisesRegex(ValueError, "Route drift"):
            verify(data, "conversion")

    def test_priced_arithmetic_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.slack_report import HERE, archive, render, verify

        data = archive("arithmetic")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "arithmetic")
        self.assertEqual(report.getvalue(), (HERE / "SLACK_ARITHMETIC.md").read_text())
        row = data["target"]["rows"][0]
        for n, method in enumerate(("single", "slack", "priced"), 1):
            self.assertEqual(sum(len(v) > 1 for v in row[method]["routes"].values()), n)
        row["priced"]["routes"] = row["slack"]["routes"]
        with self.assertRaisesRegex(ValueError, "Route drift"):
            verify(data, "arithmetic")

    def test_static_parameter_expansion(self):
        from .large.expansion import estimate

        raw = b"""
@pytest.mark.parametrize('a', [1,2,3])
class TestGroup:
    @pytest.mark.parametrize('b', argvalues=(4,5))
    @pytest.mark.parametrize('c', unknown())
    async def test_product(self,a,b,c): pass
    def helper(self): pass
    def test_single(self,a): pass
@parametrize('a', [*unknown()])
def test_dynamic(a): pass
"""
        self.assertEqual(estimate(raw), 3 * (2 * 2 + 1) + 2)
        self.assertEqual(estimate(b"def helper(): pass"), 1)

    def test_expansion_budget(self):
        from .large.expansion import placement

        for n, expected in [(4, 1), (5, 1), (6, 2), (10, 3)]:
            names = [str(i) for i in range(n)]
            values = {f: [1, 1, 1, 1] for f in reversed(names)}
            panel = ("sample", names)
            routes = placement(values, "budget", panel)
            self.assertEqual(
                [f for f in names if len(routes[f]) == 3], names[:expected]
            )
            values[names[-1]][3] = 1000
            routes = placement(values, "budget", panel)
            self.assertEqual([f for f in names if len(routes[f]) == 3], [names[-1]])
            self.assertTrue(
                all(len(w) == 1 for w in placement(values, "expanded", panel).values())
            )

    def test_expansion_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.slack_report import HERE, archive, render, verify

        data = archive("time")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "time")
        self.assertEqual(report.getvalue(), (HERE / "SLACK_TIME.md").read_text())
        next(iter(data["target"]["rows"][0]["budget"]["features"].values()))[-1] += 1
        with self.assertRaisesRegex(ValueError, "Feature drift"):
            verify(data, "time")

    def test_dependency_collection_budget(self):
        from .large.focus import focus, size_route

        names = list("abcdefghijkl")
        sizes = {f: 1 for f in names}
        panel = ("sample", names)
        routes = focus(sizes, ["l"], panel)
        self.assertEqual(routes["l"], [0])
        self.assertEqual(sum(w == [0] for w in routes.values()), 2)
        for matches in ([], names[:5], names[:-1]):
            self.assertEqual(focus(sizes, matches, panel), size_route(sizes, panel))
        for invalid in (["missing"], ["a", "a"], ["b", "a"]):
            with self.assertRaisesRegex(ValueError, "Invalid focus inputs"):
                focus(sizes, invalid, panel)

    def test_dependency_collection_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.focus_report import HERE, archive, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "FOCUS_RESULTS.md").read_text())
        data["rows"][0]["focus_first"]["matches"].clear()
        with self.assertRaisesRegex(ValueError, "Focus feature drift"):
            render(data)

    def test_manifest_worst_case_matches_explicit_scenarios(self):
        from .large.manifest import score

        weights = {"a": (7, 1), "b": (4, 3), "c": (1, 5), "d": (3, 6)}
        for owners in ([1], [0, 1, 2]):
            routes = {"a": owners, "b": [0], "c": [1], "d": [2]}
            scores = []
            for c in range(2):
                for doubled in (None, *weights):
                    loads = {f: v[c] * (1 + (f == doubled)) for f, v in weights.items()}
                    private = max(
                        sum(t for f, t in loads.items() if routes[f] == [w])
                        for w in range(3)
                    )
                    copies = sum(v[0] for f, v in weights.items() if len(routes[f]) > 1)
                    scores.append(
                        max(12 * private, 4 * sum(loads.values())) + 3 * copies
                    )
            self.assertEqual(score(routes, weights), max(scores))

    def test_manifest_choice_and_validation(self):
        from .large.manifest import route

        for n in (6, 7):
            names = [str(i) for i in range(n)]
            counts = {f: 10 for f in reversed(names)}
            panel = ("sample", names)
            routes = route(counts, counts, "hedge", panel)
            self.assertEqual(
                [f for f in names if len(routes[f]) > 1], [] if n == 6 else ["0"]
            )
            self.assertEqual(route(counts, counts, "largest", panel)["0"], [0, 1, 2])
            for bad in ({}, {**counts, "0": True}, {**counts, "0": 0}):
                with self.assertRaisesRegex(ValueError, "Invalid collection manifest"):
                    route(bad, counts, "hedge", panel)

    def test_extension_collection_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.manifest_report import HERE, archive, render, verify

        data = archive("extension")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "extension")
        self.assertEqual(
            report.getvalue(), (HERE / "MANIFEST_EXTENSION.md").read_text()
        )
        data["collection"]["ids"].pop()
        with self.assertRaisesRegex(ValueError, "Collection drift"):
            verify(data, "extension")

    def test_container_collection_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.manifest_report import HERE, archive, render, verify

        data = archive("containers")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "containers")
        self.assertEqual(
            report.getvalue(), (HERE / "MANIFEST_CONTAINERS.md").read_text()
        )
        rows = data["target"]["rows"]
        for row in rows:
            self.assertEqual(row["hedge"]["routes"], row["largest"]["routes"])
        counts = rows[0]["hedge"]["counts"]
        counts[next(iter(counts))] += 1
        with self.assertRaisesRegex(ValueError, "Transferred count or size drift"):
            verify(data, "containers")

    def test_residual_interval_decision(self):
        from .large.residual import route

        source = {
            "ids": list("abcdef"),
            "samples": [{"us": [600, 1600, 500, 200, 900, 1900]}],
            "phase_us": [100, 1000, 400, 200, 900, 1100],
        }
        self.assertEqual(route(source, "nominal")["a"], [0, 1, 2])
        self.assertEqual(route(source, "interval")["f"], [0, 1, 2])
        source["samples"].append({"us": [90000] * 6})
        self.assertEqual(route(source, "interval")["f"], [0, 1, 2])
        source["phase_us"][0] = 603
        with self.assertRaisesRegex(ValueError, "Invalid phase profile"):
            route(source, "interval")

    def test_residual_excess_matches_interior_grid(self):
        from .large.residual import excess

        setup = {"a": 100, "b": 300, "c": 100, "d": 200}
        endpoints = {"a": (50, 250), "b": (900, 950), "c": (20, 130), "d": (200, 500)}
        for owners in ([0, 1, 2], [1]):
            routes = {"a": [0], "b": [1], "c": [2], "d": owners}
            scores = []
            for step in range(11):
                costs = {
                    f: (a * (10 - step) + b * step) // 10
                    for f, (a, b) in endpoints.items()
                }
                base = sum(costs.values()) + sum(setup.values())
                total = sum(costs.values()) + sum(
                    setup[f] * len(w) for f, w in routes.items()
                )
                loads = [
                    sum(setup[f] for f, w in routes.items() if i in w)
                    + sum(costs[f] for f, w in routes.items() if w == [i])
                    for i in range(3)
                ]
                scores.append(max(total, 3 * max(loads)) - base)
            self.assertEqual(excess(routes, endpoints, setup), max(scores))

    def test_residual_groupby_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.residual_report import HERE, archive, render, verify

        data = archive("groupby")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "groupby")
        self.assertEqual(report.getvalue(), (HERE / "RESIDUAL_GROUPBY.md").read_text())
        data["target"]["rows"][0]["interval"]["trace"].pop()
        with self.assertRaisesRegex(ValueError, "Invalid ownership log"):
            verify(data, "groupby")

    def test_residual_core_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.residual_report import HERE, archive, render, verify

        data = archive("core")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "core")
        self.assertEqual(report.getvalue(), (HERE / "RESIDUAL_CORE.md").read_text())
        row = data["target"]["rows"][0]
        self.assertEqual(row["interval"]["routes"], row["nominal"]["routes"])
        row["interval"]["routes"] = row["lpt_one"]["routes"]
        with self.assertRaisesRegex(ValueError, "Route drift"):
            verify(data, "core")

    def test_indivisible_work_bound(self):
        from .large.residual import excess

        routes = {"a": [0], "b": [1], "c": [2], "d": [0, 1, 2]}
        costs = {"a": (100, 100), "b": (120, 120), "c": (130, 130), "d": (150, 300)}
        setup = {k: 10 for k in costs}
        self.assertEqual(excess(routes, costs, setup), 20)
        self.assertEqual(
            excess(routes, costs, setup, costs), 3 * (100 + 20 + 300) - (650 + 40)
        )
        peaks = {**costs, "d": (1, 2)}
        self.assertEqual(excess(routes, costs, setup, peaks), 20)

    def test_indivisible_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.residual_report import HERE, archive, render, verify

        data = archive("compile")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "compile")
        self.assertEqual(report.getvalue(), (HERE / "RESIDUAL_COMPILE.md").read_text())
        row = data["target"]["rows"][0]
        self.assertNotEqual(row["interval"]["routes"], row["indivisible"]["routes"])
        row["indivisible"]["trace"].append(0)
        with self.assertRaisesRegex(ValueError, "Invalid ownership log"):
            verify(data, "compile")

    def test_continuous_peak_between_endpoints(self):
        from .large.crossing import continuous
        from .large.residual import excess

        routes = {"a": [0], "b": [1], "c": [2], "d": [0, 1, 2]}
        costs = {"a": (100, 300), "b": (200, 200), "c": (220, 300), "d": (500, 500)}
        setup = dict.fromkeys(routes, 0)
        self.assertEqual(excess(routes, costs, setup, costs), 800)
        self.assertEqual(continuous(routes, costs, setup, {"d": [costs["d"]]}), 940)

    def test_intact_search_keeps_workers_and_ties(self):
        from .large.crossing import continuous, improve, neighbors

        routes = {"a": [0], "b": [1], "c": [2], "d": [0]}
        costs = {"a": (100, 100), "b": (50, 50), "c": (50, 50), "d": (50, 50)}
        setup = dict.fromkeys(routes, 0)
        for candidate in neighbors(routes):
            self.assertEqual({v[0] for v in candidate.values()}, {0, 1, 2})
        best = improve(routes, costs, setup)
        self.assertEqual(best, {**routes, "d": [1]})
        self.assertEqual(continuous(best, costs, setup, None), 50)
        self.assertEqual(improve(best, costs, setup), best)

    def test_continuous_signal_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.residual_report import HERE, archive, render, verify

        data = archive("signal")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "signal")
        self.assertEqual(report.getvalue(), (HERE / "RESIDUAL_SIGNAL.md").read_text())
        row = data["target"]["rows"][0]
        self.assertNotEqual(row["indivisible"]["routes"], row["crossing"]["routes"])
        row["refine"]["trace"].append(0)
        with self.assertRaisesRegex(ValueError, "Invalid ownership log"):
            verify(data, "signal")

    def test_continuous_matrix_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.residual_report import HERE, archive, render, verify

        data = archive("matrices")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "matrices")
        self.assertEqual(report.getvalue(), (HERE / "RESIDUAL_MATRICES.md").read_text())
        row = data["target"]["rows"][0]
        self.assertNotEqual(row["local"]["routes"], row["lpt_one"]["routes"])
        row["local"]["routes"] = row["lpt_one"]["routes"]
        with self.assertRaisesRegex(ValueError, "Route drift"):
            verify(data, "matrices")

    def test_scipy_process_reuse(self):
        import io
        from contextlib import redirect_stdout

        from .large.combined_report import HERE, archive, render, verify

        data = archive("scipy")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "scipy")
        self.assertEqual(report.getvalue(), (HERE / "COMBINED_SCIPY.md").read_text())
        row = data["rows"][0]
        split = row["split_lpt_one"]["jobs"]
        self.assertEqual(
            row["fixed"]["jobs"][0]["routes"],
            {**split[0]["routes"], **split[1]["routes"]},
        )
        row["split_lpt_one"]["wall_ns"] = split[0]["wall_ns"]
        with self.assertRaisesRegex(ValueError, "Uncharged job"):
            verify(data, "scipy")

    def test_pandas_process_reuse(self):
        import io
        from contextlib import redirect_stdout

        from .large.combined_report import HERE, archive, render, verify

        data = archive("pandas")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "pandas")
        self.assertEqual(report.getvalue(), (HERE / "COMBINED_PANDAS.md").read_text())
        data["oracles"][2]["outcomes"].pop()
        with self.assertRaisesRegex(ValueError, "Serial reference drift"):
            verify(data, "pandas")

    def test_delta_search_matches_full_rescoring(self):
        from random import Random

        from .large.crossing import exhaustive_step_search, improve

        rng = Random(2095)
        for n in range(4, 17):
            for _ in range(10):
                costs = {i: (rng.randrange(12), rng.randrange(12)) for i in range(n)}
                setup = {i: rng.randrange(3) for i in costs}
                routes = {
                    i: [i if i < 3 else rng.randrange(3)] for i in reversed(costs)
                }
                self.assertEqual(
                    improve(routes, costs, setup),
                    exhaustive_step_search(routes, costs, setup),
                )

    def test_stripe_width_and_coverage(self):
        from .large.route import local_plan
        from .large.stripe import placement

        ids = [f"a::{i}" for i in range(6)] + ["b::1", "c::1", "d::1"]
        for cost, width in ((110, 1), (1000, 2), (1500, 3)):
            source = {"ids": ids, "samples": [{"us": [cost] * 6 + [1000] * 3}]}
            routes = placement(source, [], "adaptive")
            self.assertEqual(routes["a"], list(range(width)))
            target = ids + ["a::new"]
            shards = local_plan(None, target, "static", routes)
            self.assertTrue(all(shards))
            self.assertEqual(
                sorted(i for part in shards for i in part), list(range(len(target)))
            )
            for i in range(6):
                self.assertIn(i, shards[i % width])
            self.assertIn(9, shards[0])

    def test_pinned_search(self):
        from .large.crossing import improve

        routes = {"a": [0], "b": [0], "c": [1], "d": [2]}
        costs = {f: (v, v) for f, v in zip(routes, (4, 8, 3, 6))}
        setup = dict.fromkeys(costs, 0)
        self.assertNotEqual(improve(routes, costs, setup), routes)
        self.assertEqual(improve(routes, costs, setup, pinned=("a", "b")), routes)

    def test_delta_archive(self):
        import io
        import json
        from contextlib import redirect_stdout

        from .large.delta import HERE, render

        data = json.loads((HERE / "delta.json").read_text())
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "DELTA_RESULTS.md").read_text())
        data["signal"]["rows"][0]["delta"] = 0
        with self.assertRaisesRegex(ValueError, "Timing block drift"):
            render(data)

    def test_delta_execution_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.combined_report import HERE, archive, render

        data = archive("delta")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "delta")
        self.assertEqual(report.getvalue(), (HERE / "COMBINED_DELTA.md").read_text())
        for row in data["rows"]:
            self.assertEqual(
                row["original"]["jobs"][0]["routes"], row["delta"]["jobs"][0]["routes"]
            )

    def test_worker_overhead_estimation(self):
        from .large.slope import estimate

        def job(rate, base=1000000, sizes=(30, 150, 350)):
            return {
                "runs": [
                    {
                        "protocol_us": [17] * n,
                        "plan_ns": n * 3000,
                        "process_ns": 1000 * (base + n * (20 + rate)),
                    }
                    for n in sizes
                ]
            }

        self.assertEqual(estimate([job(80), job(60, 10000)]), 70)
        self.assertEqual(estimate([job(75, sizes=(1, 2, 100))]), 50)
        self.assertEqual(estimate([job(75, sizes=(1, 2, 101))]), 75)
        self.assertEqual(estimate([job(-5)]), 0)
        self.assertEqual(estimate([job(900)]), 500)

    def test_worker_overhead_placement(self):
        from .large.residual import route
        from .large.slope import placement

        source = {
            "ids": list("abcdef"),
            "samples": [{"us": [100, 200, 300, 400, 500, 600]}],
            "phase_us": [50] * 6,
        }
        control = route(source, "local")
        for method in ("fixed50", "fitted", "robust"):
            self.assertEqual(placement(source, [], method), control)

    def test_worker_overhead_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.combined_report import HERE, archive, render, verify

        data = archive("slope")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "slope")
        self.assertEqual(report.getvalue(), (HERE / "COMBINED_SLOPE.md").read_text())
        row = data["rows"][0]
        row["robust"]["jobs"][0]["routes"] = row["lpt_one"]["jobs"][0]["routes"]
        with self.assertRaisesRegex(ValueError, "Route drift"):
            verify(data, "slope")

    def test_constrained_prefix_search(self):
        from .large.prefix import costs, objective, placement, prefix

        source = {
            "ids": ["a::risk", "a::other", "b::case", "c::case", "d::case"],
            "samples": [{"us": [30, 5, 100, 10, 30]}, {"us": [10, 40, 30, 90, 20]}],
        }
        work = costs(source, "risk")
        routes = {"a": [0], "b": [1], "c": [2], "d": [0]}
        self.assertEqual(objective(routes, work), (180, 220))
        initial = placement(source)
        self.assertEqual(prefix(source, "absent"), initial)
        after = objective(prefix(source, "risk"), work)
        before = objective(initial, work)
        self.assertLessEqual(after, before)
        self.assertLessEqual(100 * after[1], 105 * before[1])
        with self.assertRaisesRegex(ValueError, "Missing dependency"):
            prefix(source, "")

    def test_registry_constraint(self):
        from .large.registry import CONSUMER, EXTRA, PROVIDER, bound, check_missing

        ids = [
            PROVIDER + "::test_registration",
            "a::test_a",
            "b::test_b",
            CONSUMER + "::test_base",
        ]
        routes = bound({"ids": ids, "samples": [{"us": [1, 2, 3, 4]}]})
        self.assertEqual(routes[PROVIDER], routes[CONSUMER])
        self.assertEqual({w for (w,) in routes.values()}, {0, 1, 2})
        check_missing(ids + [EXTRA], [CONSUMER], ids[-1:])
        for observed in ([], ids[-1:] + [EXTRA], ids[-2:]):
            with self.assertRaisesRegex(ValueError, "Unexpected registration"):
                check_missing(ids + [EXTRA], [CONSUMER], observed)

    def test_cold_stripe_score(self):
        from .large.cold_stripe import route, score

        weights = {"a": [3, 5, 9], "b": [7, 2, 5], "c": [4, 8, 2], "d": [5, 1, 5]}
        panel = ("pandas", list(weights))
        for n in range(4):
            routes = {f: [0, 1, 2] if i < n else [i % 3] for i, f in enumerate(weights)}
            brute = max(
                sum(
                    (3 + (36 if f == shock else 12) // len(owners)) * weights[f][c]
                    for f, owners in routes.items()
                    if w in owners
                )
                for w in range(3)
                for c in range(3)
                for shock in weights
            )
            self.assertEqual(score(routes, weights), brute)
        r = route(weights, "minimax_stripes", panel)
        scaled = {f: [x, 3 * y, 2 * z] for f, (x, y, z) in weights.items()}
        self.assertEqual(r, route(scaled, "minimax_stripes", panel))
        with self.assertRaisesRegex(ValueError, "Invalid cold"):
            route({}, "minimax_stripes", panel)

    def test_property_coverage(self):
        from .large.bytecode_report import check_properties

        ids = ["a", "b::test_round_sanity[round]", "c"]
        job = {
            "shards": [[1, 0], [2], []],
            "runs": [{"properties": [ids[1]]}, {"properties": []}, {"properties": []}],
        }
        check_properties(ids, [ids[1]], job)
        with self.assertRaisesRegex(ValueError, "manifest"):
            check_properties(ids, [], job)
        job["runs"][0]["properties"].clear()
        with self.assertRaisesRegex(ValueError, "coverage drift"):
            check_properties(ids, [ids[1]], job)

    def test_rounding_limits(self):
        import io
        import json
        from contextlib import redirect_stdout

        from .large.rounding import HERE, nearest, render, verify

        self.assertEqual([nearest(n, 2) for n in (-3, -1, 1, 3)], [-4, 0, 0, 4])
        self.assertIsNone(nearest(-9223372036854775500, 1000))
        runs = json.loads((HERE / "rounding.json").read_bytes())
        with redirect_stdout(io.StringIO()) as out:
            render(runs)
        self.assertEqual(out.getvalue(), (HERE / "ROUNDING.md").read_text())
        runs[0]["rows"][0][3] = 0
        with self.assertRaisesRegex(ValueError, "integer oracle"):
            verify(runs)

    def test_import_cost(self):
        from .large.import_cache import CUTOFF, choose
        from .large.import_cost import crossover, fit
        from .large.transfer_report import archive

        rows = archive("index")["rows"]
        self.assertEqual(int(max(fit(rows))), CUTOFF)
        with self.assertRaisesRegex(ValueError, "seven"):
            fit(rows[:-1])
        row = rows[0]
        row["targets"]["live_large"]["job"]["wall_ns"] = 0
        with self.assertRaisesRegex(ValueError, "Nonpositive"):
            crossover(row)
        entries = {"b.py": [14174, 0, 0], "a.py": [14173, 7, 7]}
        for rule in ("bound", "bounded"):
            self.assertEqual(choose(entries, rule), ["b.py"])
        self.assertEqual(choose(entries, "threaded"), ["a.py", "b.py"])

    def test_prefetch_order_and_accounting(self):
        from .large.prefetch import audit, select

        entries = {"b": [15000, 7, 7], "a": [17000, 7, 7], "c": [600, 7, 7]}
        self.assertEqual(select(entries, "lexical", None), ["a", "b"])
        self.assertEqual(select(entries, "early", ["b", "c", "a"]), ["b", "a"])
        with self.assertRaisesRegex(ValueError, "Invalid import order"):
            select(entries, "early", ["b", "a", "a"])
        item = {
            "linked": ["a"],
            "collisions": ["b"],
            "cache": [2, 32000],
            "elapsed_ns": 123,
            "launch_ns": 6,
            "restore_ns": 10,
            "background_ns": 72,
            "load_ns": 3,
            "job": {"wall_ns": 110},
        }
        audit(item, ["b", "a"], set(entries))
        for changes in (
            {"linked": []},
            {"collisions": ["a"]},
            {"collisions": ["b", "b"]},
            {"collisions": ["c"]},
        ):
            with self.assertRaisesRegex(ValueError, "admission drift"):
                audit({**item, **changes}, ["b", "a"], set(entries))
        for changes in ({"launch_ns": 11}, {"background_ns": 124}, {"elapsed_ns": 122}):
            with self.assertRaisesRegex(ValueError, "timing drift"):
                audit({**item, **changes}, ["b", "a"], set(entries))

    def test_prefetch_reports(self):
        import io
        from contextlib import redirect_stdout

        from .large.prefetch_report import HERE, archive, render

        for project in ("index", "graph"):
            with self.subTest(project=project), redirect_stdout(io.StringIO()) as out:
                render(archive(project), project)
                self.assertEqual(
                    out.getvalue(),
                    (HERE / f"PREFETCH_{project.upper()}.md").read_text(),
                )

    def test_directory_reports(self):
        import io
        from contextlib import redirect_stdout

        from .large.directory_report import archive, render
        from .large.transfer_report import HERE

        for project in ("index", "graph", "numerical", "mixed"):
            with self.subTest(project=project), redirect_stdout(io.StringIO()) as out:
                render(archive(project), project)
                self.assertEqual(
                    out.getvalue(),
                    (HERE / f"DIRECTORY_{project.upper()}.md").read_text(),
                )

    def test_capture_evidence(self):
        from .large.capture_guard import audit

        def arm(mode):
            obs = {"mode": mode, "sections": [["file::one", "Captured stdout call"]]}
            if mode == "guard":
                obs["counts"] = [5, 1]
            return {"job": {"runs": [{"capture_guard": obs}], "shards": [[0]]}}

        row = {"single_stock": arm("stock"), "single_guard": arm("guard")}
        audit(row, ["file::one"])
        obs = row["single_guard"]["job"]["runs"][0]["capture_guard"]
        obs["sections"] = []
        with self.assertRaisesRegex(ValueError, "section drift"):
            audit(row, ["file::one"])
        obs["counts"] = [2, 1]
        with self.assertRaisesRegex(ValueError, "snapshot counts"):
            audit(row, ["file::one"])

    def test_junit_audit(self):
        from .large.junit_check import audit

        state = {
            "mode": "fused",
            "fused": 1,
            "cases": 2,
            "check_ns": 100,
            "errors": 1,
            "skipped": 0,
            "failures": 0,
        }
        job = {"shards": [[0, 1]], "runs": [{"us": [1, 2], "junit": state}]}
        row = {"single_fused": {"job": job}}
        outcomes = [[["call", "passed", False]], [["setup", "failed", False]]]
        audit(row, outcomes)
        for key, wrong in (
            ("cases", 3),
            ("errors", 0),
            ("check_ns", 0),
            ("fused", 2),
            ("mode", "stock"),
        ):
            job["runs"][0]["junit"] = {**state, key: wrong}
            with self.assertRaisesRegex(ValueError, "JUnit evidence"):
                audit(row, outcomes)

    def test_capture_reports(self):
        import io
        from contextlib import redirect_stdout

        from .large.capture_report import HERE, archive, render

        for project in ("graph", "numerical"):
            with self.subTest(project=project), redirect_stdout(io.StringIO()) as out:
                render(archive(project), project)
                self.assertEqual(
                    out.getvalue(), (HERE / f"CAPTURE_{project.upper()}.md").read_text()
                )

    def test_junit_reports(self):
        import io
        from contextlib import redirect_stdout

        from .large.capture_report import HERE, archive, render

        for project in ("index", "pooled"):
            with self.subTest(project=project), redirect_stdout(io.StringIO()) as out:
                render(archive(project, "junit"), project, "junit")
                self.assertEqual(
                    out.getvalue(), (HERE / f"JUNIT_{project.upper()}.md").read_text()
                )

    def test_stopped_junit_checkpoint(self):
        from .large.capture_report import archive, verify

        partial = archive("mixed_stopped", "junit")
        with self.assertRaisesRegex(ValueError, "Incomplete blocks"):
            verify(partial, "mixed", instrument="junit")
        verify(partial, "mixed", instrument="junit", stopped=True)

    def test_serial_unicode_report(self):
        import gzip
        import io
        import json
        from contextlib import redirect_stdout

        from .large.unicode_study import HERE, render

        rows = json.loads(gzip.decompress((HERE / "unicode.json.gz").read_bytes()))
        with redirect_stdout(io.StringIO()) as out:
            render(rows)
        self.assertEqual(out.getvalue(), (HERE / "UNICODE_RESULTS.md").read_text())
        rows[0][3] = 1
        with self.assertRaisesRegex(ValueError, "Exit status drift"):
            render(rows)

    def test_anchor_reservation(self):
        from .large.anchor_order import place, worker
        from .large.stream import replay

        profile = {f: [3, 150, 1, 2, 1, 1, 1] for f in "abcde"}
        profile["a"] = [9, 450, 4500, 4500, 1000, 3000, 5000]
        profile["e"] = [6, 300, 1000, 1000, 600, 700, 700]
        files, striped = place(profile, list("abcde"), True, "anchor", "e")
        self.assertTrue(striped)
        self.assertEqual(worker(files, True, "e"), 0)
        self.assertEqual(
            place(profile, list("abcde"), True, "front", "e"), (list("eabcd"), False)
        )
        self.assertFalse(place(profile, list("abcde"), True, "anchor", "a")[1])
        with self.assertRaisesRegex(ValueError, "not private"):
            worker(files, True, "d")
        ids = [f"{f}::{i}" for f in "abcde" for i in range(profile[f][0])]
        runs = [
            {
                "claims": [0] if w == 2 else [],
                "collect_ns": [2] * (2 + int(w == 2)),
                "plan_ns": 1,
                "process_ns": 30,
            }
            for w in range(3)
        ]
        shards = replay(ids, files, True, [2], runs, reserved="e")
        self.assertEqual(shards[0], list(range(18, 24)) + [0, 3, 6])
        self.assertEqual(shards[1], [1, 4, 7, 9, 10, 11])
        self.assertEqual(shards[2], [2, 5, 8, 12, 13, 14, 15, 16, 17])

    def test_failure_context(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from .large.transfer_cache import failure_context

        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "trial.json"
            report = Path(tmp) / "report-inline-0.json"
            report.write_text(
                json.dumps(
                    {
                        "reports": [["case", "call", "failed", False, 8]],
                        "diagnostics": ["not retained"],
                    }
                )
            )
            with (
                self.assertRaisesRegex(RuntimeError, "verdict"),
                failure_context(path, tmp, 2) as state,
            ):
                state["arm"] = "front_stock"
                raise RuntimeError("verdict")
            saved = json.loads(path.with_suffix(".failure.json").read_bytes())
            self.assertEqual(saved["arm"], "front_stock")
            self.assertNotIn("diagnostics", saved["workers"][report.name])

    def test_local_notice(self):
        import io
        import os
        import sys
        from contextlib import redirect_stdout
        from time import perf_counter_ns

        from .large.notice import audit, launch

        program = """
import json,os,socket,time
s=socket.socket(fileno=int(os.environ['D159_FD']))
s.send(json.dumps(['case','call',time.perf_counter_ns()]).encode())
"""
        began = perf_counter_ns()
        with redirect_stdout(io.StringIO()) as out:
            proc, events = launch(
                [sys.executable, "-c", program], None, os.environ, began
            )
        self.assertEqual(proc.returncode, 0)
        self.assertIn("provisional", out.getvalue())
        run = {"reports_ns": [["case", events[0][2]]], "notices": events}
        wall = perf_counter_ns() - began
        audit(run, wall)
        with self.assertRaisesRegex(ValueError, "timing drift"):
            audit(run, events[0][3])
        with self.assertRaisesRegex(ValueError, "Missing"):
            audit({**run, "notices": []}, wall)
        with self.assertRaisesRegex(ValueError, "Missing"):
            audit({**run, "notices": events * 2}, wall)

    def test_worker_history_report(self):
        import io
        from contextlib import redirect_stdout

        from .large.worker_history_report import HERE, archive, render

        jobs = archive()
        with redirect_stdout(io.StringIO()) as out:
            self.assertTrue(render(jobs))
        self.assertEqual(
            out.getvalue(), (HERE / "WORKER_HISTORY_RESULTS.md").read_text()
        )
        with self.assertRaisesRegex(ValueError, "Incomplete history"):
            render(jobs[:-1])

    def test_reservation_report(self):
        import io
        from contextlib import redirect_stdout

        from .large.reservation_report import HERE, archive, render

        with redirect_stdout(io.StringIO()) as out:
            render(archive())
        self.assertEqual(out.getvalue(), (HERE / "ANCHOR_MIXED.md").read_text())

    def test_notice_reports(self):
        import io
        from contextlib import redirect_stdout

        from .large.notice_study import HERE, PANELS, archive, render

        for project in PANELS:
            with self.subTest(project=project):
                data = archive(project)
                with redirect_stdout(io.StringIO()) as out:
                    render(data, project)
                self.assertEqual(
                    out.getvalue(), (HERE / f"NOTICE_{project.upper()}.md").read_text()
                )

    def test_elastic_width(self):
        from .large.live import dispatch
        from .large.stream import replay

        files = list("abcd")
        for cost, expected in [(600, 1), (1800, 2), (6000, 3)]:
            profile = {
                f: [6, 300, t // 2, t // 2, t // 3, t // 3, t // 3]
                for f, t in zip(files, [cost, 600, 600, 600])
            }
            self.assertEqual(dispatch(profile, "elastic"), (files, expected))
        ids = ["a::0", "a::1", "a::2", "a::3", "b::0", "c::0", "d::0"]
        for width, expected in [
            (1, [[0, 1, 2, 3], [4], [5, 6]]),
            (2, [[0, 2], [1, 3], [4, 5, 6]]),
            (3, [[0, 3], [1], [2, 4, 5, 6]]),
        ]:
            runs = [
                {"claims": [], "collect_ns": [1], "plan_ns": 1, "process_ns": 15}
                for _ in range(3)
            ]
            runs[2].update(claims=list(range(width)), collect_ns=[1] * (1 + width))
            self.assertEqual(replay(ids, files, width, [2] * width, runs), expected)
        with self.assertRaisesRegex(ValueError, "Invalid stripe width"):
            replay(ids, files, 4, [], runs)

    def test_elastic_reports(self):
        import io
        from contextlib import redirect_stdout

        from .large.elastic_report import HERE, PANELS, archive, render

        for project in PANELS:
            with self.subTest(project=project):
                with redirect_stdout(io.StringIO()) as out:
                    render(archive(project), project)
                self.assertEqual(
                    out.getvalue(), (HERE / f"ELASTIC_{project.upper()}.md").read_text()
                )

    def test_width_sensitivity(self):
        import io
        from contextlib import redirect_stdout

        from .large.elastic_report import HERE
        from .large.width_sensitivity import render, screen

        with redirect_stdout(io.StringIO()) as out:
            render()
        self.assertEqual(
            out.getvalue(), (HERE / "WIDTH_SENSITIVITY_RESULTS.md").read_text()
        )
        with self.assertRaises(ValueError):
            list(screen([]))

    def test_width_trial(self):
        import io
        from contextlib import redirect_stdout

        from .large.width_report import HERE, archive, render, verify

        data = archive()
        with redirect_stdout(io.StringIO()) as out:
            render(data)
        self.assertEqual(out.getvalue(), (HERE / "WIDTH_TRIAL.md").read_text())
        data["target"]["rows"][0]["fixed"]["load_ns"] = 0
        with self.assertRaisesRegex(ValueError, "Missing profile read"):
            verify(data)

    def test_quorum_tail(self):
        from .large.prefetch import select

        entries = {
            "a": [7087, 0, 7],
            "b": [14173, 7, 3],
            "c": [14174, 0, 0],
            "d": [7086, 7, 7],
        }
        prior = list(entries)
        self.assertEqual(select(entries, "early", prior), ["c"])
        self.assertEqual(select(entries, "half", prior), ["c", "a", "b"])
        self.assertEqual(select(entries, "quorum", prior), ["c", "a"])
        self.assertEqual(select(entries, "all", prior), ["c", "a", "b", "d"])
        with self.assertRaises(ValueError):
            select(entries, "quorum", prior[:-1])

    def test_quorum_reports(self):
        import io
        from contextlib import redirect_stdout

        from .large.quorum_report import HERE, PANELS, archive, render

        for project in PANELS:
            with self.subTest(project=project):
                with redirect_stdout(io.StringIO()) as out:
                    render(archive(project), project)
                self.assertEqual(
                    out.getvalue(), (HERE / f"QUORUM_{project.upper()}.md").read_text()
                )

    def test_timely_optimum(self):
        from itertools import combinations

        from .large.timely import batches, schedule

        prior = list("abcdefg")
        for weights in product((1, 3), repeat=7):
            entries = {f: [v, 0, 1] for f, v in zip(prior, weights)}
            for mode, rate in (("robust", 2), ("point", 3)):
                plan, n = schedule(entries, prior, prior, mode)
                self.assertEqual(sorted(plan), prior)
                allowed = [i * rate // 5 for i in range(1, 8)]

                def feasible(indices, limits=allowed):
                    return all(j <= limits[i] for j, i in enumerate(indices, 1))

                self.assertTrue(feasible([prior.index(f) for f in plan[:n]]))
                best = max(
                    sum(weights[i] for i in ids)
                    for k in range(8)
                    for ids in combinations(range(7), k)
                    if feasible(ids)
                )
                self.assertEqual(sum(entries[f][0] for f in plan[:n]), best)
        self.assertEqual([len(x) for x in batches(list(range(40)), 19)], [16, 3, 16, 5])
        self.assertEqual(schedule(entries, prior, ["g", "c"], "merge"), (["c", "g"], 2))
        with self.assertRaisesRegex(ValueError, "selection"):
            schedule(entries, prior, ["b", "b"], "point")

    def test_timely_reports(self):
        import io
        from contextlib import redirect_stdout

        from .large.quorum_report import HERE, archive, render

        for project in ("index", "graph"):
            with self.subTest(project=project):
                with redirect_stdout(io.StringIO()) as out:
                    render(archive(project, "timely"), project, "timely")
                self.assertEqual(
                    out.getvalue(), (HERE / f"TIMELY_{project.upper()}.md").read_text()
                )

    def test_fractional_regret(self):
        from fractions import Fraction
        from itertools import permutations

        from .large.timely import RATES, choose, prefix

        self.assertEqual(choose({"a": (1, 5)})[1], 0)
        rng = Random(10174)
        for _ in range(12):
            jobs = {
                i: (r, rng.randrange(1, 100))
                for i, r in enumerate(sorted(rng.sample(range(1, 14), 6)))
            }

            def value(plan, rate, items=jobs):
                return sum(
                    items[k][1]
                    for i, k in enumerate(plan, 1)
                    if 10 * i <= rate * items[k][0]
                )

            bounds = {r: max(value(p, r) for p in permutations(jobs)) for r in RATES}
            candidates = {
                0: (list(jobs), len(jobs)),
                **{r: prefix(jobs, r) for r in RATES},
            }
            scores = {
                k: min(Fraction(value(plan, r), bounds[r]) for r in RATES)
                for k, (plan, _) in candidates.items()
            }
            winner = max(scores, key=scores.get)
            self.assertEqual(choose(jobs), (candidates[winner], winner, scores))

    def test_regret_reports(self):
        import io
        from contextlib import redirect_stdout

        from .large.quorum_report import HERE, archive, render

        for project in ("index", "graph", "numerical", "mixed"):
            with self.subTest(project=project):
                with redirect_stdout(io.StringIO()) as out:
                    render(archive(project, "regret"), project, "regret")
                self.assertEqual(
                    out.getvalue(), (HERE / f"REGRET_{project.upper()}.md").read_text()
                )

    def test_pool_signal(self):
        from .large.pool_signal import PANEL, inputs, placement, pool

        profile, _, _ = inputs()
        counts = {f: int(f in pool.PAIR) for f in PANEL[1]}
        self.assertEqual(placement(profile, counts), pool.ROUTERS["pool"](profile))
        self.assertEqual(
            placement(profile, dict.fromkeys(counts, 1)), pool.placement(profile)
        )
        with self.assertRaises(ValueError):
            placement(profile, {})

    def test_pool_signal_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.pool_signal import HERE, archive, render, verify

        data = archive()
        with redirect_stdout(io.StringIO()) as out:
            render(data)
        self.assertEqual(out.getvalue(), (HERE / "POOL_SIGNAL_RESULTS.md").read_text())
        counts = data["rows"][-1]["signal"]["job"]["counts"]
        counts[next(iter(counts))] += 1
        with self.assertRaisesRegex(ValueError, "Route drift"):
            verify(data)

    def test_stream_bundle(self):
        from .large.stream import replay

        files = list("abcdef")
        ids = [f + "::test" for f in files]
        runs = [
            {"plan_ns": 1, "process_ns": 20, "collect_ns": [1] * n, "claims": claims}
            for n, claims in [(3, [1]), (1, []), (2, [0])]
        ]
        self.assertEqual(
            replay(ids, files, False, [2, 0], runs, bundle=2), [[0, 1, 5], [2], [3, 4]]
        )
        for invalid in (0, 5, True, -1):
            with self.assertRaisesRegex(ValueError, "bundle"):
                replay(ids, files, False, [2, 0], runs, bundle=invalid)
        with self.assertRaisesRegex(ValueError, "bundle"):
            replay(ids, files, True, [2, 0], runs, bundle=2)

    def test_pool_queue_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.pool_queue_report import HERE, RELEASES, archive, render, verify

        for release in RELEASES:
            with self.subTest(release=release):
                data = archive(release)
                with redirect_stdout(io.StringIO()) as out:
                    render(data, release)
                self.assertEqual(
                    out.getvalue(), (HERE / f"POOL_QUEUE_{release}.md").read_text()
                )
                data["rows"][0]["queue"]["job"]["trace"][0] = 9
                with self.assertRaisesRegex(ValueError, "file log"):
                    verify(data, release)

    def test_fanout_signal(self):
        from .large.fanout import PANEL, hits, order

        self.assertEqual(
            hits(
                b"f(n_jobs=1); g(n_jobs=-1); h(n_jobs=2); a(n_jobs=n); b(n_jobs=True)"
            ),
            1,
        )
        self.assertEqual(hits(b"# n_jobs=2"), 0)
        features = {f: [i + 1] for i, f in enumerate(PANEL[1])}
        counts = dict.fromkeys(features, 0)
        counts[PANEL[1][0]] = 1
        counts[PANEL[1][1]] = 2
        files, k = order(features, counts)
        self.assertEqual((files[:k], k), (PANEL[1][:2], 2))
        self.assertEqual(files[k:], PANEL[1][2:][::-1])

    def test_fanout_report(self):
        import io
        from contextlib import redirect_stdout

        from .large.fanout import HERE, archive, render, verify

        data = archive()
        with redirect_stdout(io.StringIO()) as out:
            render(data)
        self.assertEqual(out.getvalue(), (HERE / "FANOUT_RESULTS.md").read_text())
        counts = data["target"]["rows"][-1]["syntax"]["job"]["counts"]
        counts[next(iter(counts))] += 1
        with self.assertRaisesRegex(ValueError, "Signal drift"):
            verify(data)

    def test_cold_queue_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.cold_queue import HERE, archive, render, verify

        data = archive()
        with redirect_stdout(io.StringIO()) as out:
            render(data)
        self.assertEqual(out.getvalue(), (HERE / "COLD_QUEUE_RESULTS.md").read_text())
        data["rows"][0]["live"]["load_ns"] = 1
        with self.assertRaisesRegex(ValueError, "Unexpected read"):
            verify(data)

    def test_tail_claims(self):
        from tempfile import TemporaryFile

        from .large.queue_runner import TailClaims
        from .large.stream import replay

        names = list("abcdefg")
        ids = [f + "::test" for f in names]
        with TemporaryFile("a+b", buffering=0) as log:
            for tail in range(5):
                for trace in product(range(3), repeat=4):
                    log.truncate(0)
                    cursors = [TailClaims(4, tail) for _ in range(3)]
                    claims = [[], [], []]
                    for w in trace:
                        claims[w].append(cursors[w].claim(log, w))
                    self.assertEqual(cursors[0].claim(log, 0), 4)
                    runs = [
                        {
                            "plan_ns": 1,
                            "process_ns": 15,
                            "claims": c,
                            "collect_ns": [1] * (1 + len(c)),
                        }
                        for c in claims
                    ]
                    self.assertEqual(
                        replay(ids, names, False, trace, runs, tail=tail),
                        [[w] + [3 + i for i in c] for w, c in enumerate(claims)],
                    )
        with self.assertRaises(ValueError):
            TailClaims(2, 3)

    def test_steal_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.steal_report import HERE, PANELS, archive, render, verify

        for project in PANELS:
            with self.subTest(project=project):
                data = archive(project)
                with redirect_stdout(io.StringIO()) as out:
                    render(data, project)
                self.assertEqual(
                    out.getvalue(), (HERE / f"STEAL_{project.upper()}.md").read_text()
                )
                job = data["rows"][0]["steal"]
                job["civil_ns"] = job["elapsed_ns"] + 10**9 + 1
                self.assertIn((1, "steal"), verify(data, project)[-1])
                job["job"]["trace"][0] = 3
                with self.assertRaisesRegex(ValueError, "file log"):
                    verify(data, project)

    def test_frontier(self):
        from itertools import product

        from .large.frontier import hedge

        names = ["a", "b", "c"]
        # The compromise wins despite never leading either scenario.
        v = {"a": [9, 1], "b": [1, 9], "c": [6, 6]}
        self.assertEqual(hedge(names, v), ["c", "a", "b"])
        for x, y in product((1, 3, 10**30), repeat=2):
            scaled = {f: [a * x, b * y] for f, (a, b) in reversed(list(v.items()))}
            self.assertEqual(hedge(names, scaled), ["c", "a", "b"])
        self.assertEqual(hedge(names, {"a": [2], "b": [5], "c": [3]}), ["b", "c", "a"])
        for invalid in ([], [0, 1], [True, 1], [1, 2, 3]):
            with self.assertRaises(ValueError):
                hedge(names, dict(v, a=invalid))

    def test_frontier_archives(self):
        import io
        from contextlib import redirect_stdout

        from .large.frontier_report import HERE, PANELS, archive, render, verify

        for project in (*PANELS, "optimize"):
            with self.subTest(project=project):
                data = archive(project)
                with redirect_stdout(io.StringIO()) as out:
                    render(data, project)
                self.assertEqual(
                    out.getvalue(),
                    (HERE / f"FRONTIER_{project.upper()}.md").read_text(),
                )
                if project == "fanout":
                    data["rows"][0]["frontier"]["load_ns"] = 0
                    with self.assertRaisesRegex(ValueError, "Profile read"):
                        verify(data, project)

    def test_peak_width(self):
        from fractions import Fraction

        from .large.peak_width import bounds

        ids = [f"a::case{i}" for i in range(6)] + ["b::x", "c::x", "d::x"]
        # One profile concentrates a large share on even indices.
        flat = [1000] * 6 + [500] * 3
        skew = [1900, 100] * 3 + [500] * 3
        source = {"ids": ids, "samples": [{"us": v} for v in (flat, flat, skew)]}
        risk = bounds(source, "a")
        self.assertEqual(risk[1], Fraction(3 * 6300, 7950))
        self.assertEqual(risk[2], Fraction(3 * 6000, 7950))
        self.assertEqual(risk[3], Fraction(18000, 12000))
        self.assertEqual(min(risk, key=risk.get), 3)
        source["samples"].pop()
        with self.assertRaises(ValueError):
            bounds(source, "a")

    def test_frontier_feedback(self):
        import io
        from contextlib import redirect_stdout

        from .large.frontier_feedback import archive, render, verify
        from .large.frontier_report import HERE

        data = archive("index")
        with redirect_stdout(io.StringIO()) as out:
            render(data)
        self.assertEqual(out.getvalue(), (HERE / "FRONTIER_INDEX.md").read_text())
        runs = data["rows"][0]["frontier"]["job"]["runs"]
        next(r for r in runs if r["notices"])["notices"].clear()
        with self.assertRaisesRegex(ValueError, "notification"):
            verify(data)

    def test_peak_width_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.peak_width_report import HERE, archive, render

        with redirect_stdout(io.StringIO()) as out:
            render(archive("pooled"), "pooled")
        self.assertEqual(out.getvalue(), (HERE / "PEAK_WIDTH_POOLED.md").read_text())

    def test_directory_restore(self):
        import os
        import py_compile
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from .large.directory import restore
        from .large.import_cache import cached

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            old, new, source, dest = (
                root / k for k in ("old", "new", "source", "dest")
            )
            for base in (old, new):
                (base / "pkg").mkdir(parents=True)
            entries = []
            for i in range(8):
                rel = Path("pkg") / f"module{i}.py"
                a, b = old / rel, new / rel
                a.write_text("v=1")
                b.write_text("v=2" if i == 2 else "v=1")
                os.utime(b, ns=(a.stat().st_atime_ns, a.stat().st_mtime_ns))
                pyc = cached(source, a)
                py_compile.compile(
                    str(a),
                    str(pyc),
                    doraise=True,
                    invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP,
                )
                if i == 1:
                    b.unlink()
                    os.link(a, b)
                if i == 3:
                    b.unlink()
                if i == 4:
                    b.unlink()
                    b.symlink_to(a)
                if i == 5:
                    pyc.write_bytes(b"bad")
                if i == 6:
                    pyc.rename(pyc.with_suffix(".other"))
                    pyc.symlink_to(pyc.with_suffix(".other"))
                if i == 7:
                    os.utime(b, (1, 1))
                entries.append("wheel/" + str(rel))
            linked = restore(entries, {"wheel": old}, {"wheel": new}, source, dest)
            self.assertEqual(linked, entries[:2])
            # Workers may already have published files when prefetch arrives.
            other = root / "race"
            target = cached(other, new / "pkg/module0.py")
            target.parent.mkdir(parents=True)
            target.write_bytes(b"worker output")
            collisions = []
            published = restore(
                entries,
                {"wheel": old},
                {"wheel": new},
                source,
                other,
                collisions=collisions,
            )
            self.assertEqual(target.read_bytes(), b"worker output")
            self.assertEqual(collisions, entries[:1])
            self.assertEqual(published, entries[1:2])
            with self.assertRaises(FileExistsError):
                restore(entries, {"wheel": old}, {"wheel": new}, source, other)

            for key in linked:
                rel = key.split("/", 1)[1]
                self.assertTrue(
                    cached(source, old / rel).samefile(cached(dest, new / rel))
                )
            with self.assertRaisesRegex(ValueError, "Invalid cache path"):
                restore(["wheel/../bad.py"], {}, {}, source, dest)

    def test_threaded_restore(self):
        import os
        import py_compile
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        from .large.import_cache import cached, restore

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, site = root / "before", root / "site"
            (site / "pkg").mkdir(parents=True)
            entries = {}
            for i in range(10):
                path = site / "pkg" / f"mod{i}.py"
                path.write_text("v=1")
                pyc = cached(source, path)
                py_compile.compile(
                    str(path),
                    str(pyc),
                    doraise=True,
                    invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP,
                )
                entries[f"wheel/pkg/{path.name}"] = [pyc.stat().st_size, 7, 7]
            path.unlink()
            with patch("sysconfig.get_path", return_value=str(site)):
                actual = restore(entries, "threaded", site, source, root / "dest")
                self.assertEqual(actual, sorted(entries)[:-1])
                for key in actual:
                    path = site / key.split("/", 1)[1]
                    self.assertTrue(
                        os.path.samefile(
                            cached(source, path), cached(root / "dest", path)
                        )
                    )
                with self.assertRaisesRegex(ValueError, "Invalid cache path"):
                    restore(
                        {"wheel/../oops.py": [20, 0, 0]},
                        "threaded",
                        site,
                        source,
                        root / "bad",
                    )

    def test_transfer_reports(self):
        import io
        from contextlib import redirect_stdout

        from .large.transfer_report import HERE, archive, audit_cache, render

        for project in ("index", "graph", "numerical", "mixed"):
            data = archive(project)
            with self.subTest(project=project), redirect_stdout(io.StringIO()) as out:
                render(data, project)
                expected = HERE / f"TRANSFER_{project.upper()}.md"
                self.assertEqual(out.getvalue(), expected.read_text())
            row = data["rows"][0]
            row["targets"]["live_large"]["linked"].pop()
            with self.assertRaisesRegex(ValueError, "Inconsistent cache admission"):
                audit_cache(row["entries"], row["targets"])

    def test_exposure_orders(self):
        from .large.exposure import dispatch, summary

        ids = [
            f"{name}::test_{'dateutil' if i < hits else 'other'}_{i}"
            for name, hits in zip("abcd", (3, 2, 1, 0))
            for i in range(6)
        ]
        profile = {
            "a": [6, 300, 6000, 6000, 4000, 4000, 4000],
            "b": [6, 300, 600, 0, 600, 0, 0],
            "c": [6, 300, 300, 300, 200, 200, 200],
            "d": [6, 300, 9000, 9000, 6000, 6000, 6000],
        }
        rates = summary(ids, profile)
        self.assertEqual(dispatch(rates, "count"), (list("abcd"), False))
        self.assertEqual(dispatch(rates, "point"), (list("bcad"), False))
        self.assertEqual(dispatch(rates, "upper"), (list("cbad"), False))
        with self.assertRaisesRegex(ValueError, "population"):
            summary(ids[:-1], profile)
        rates["b"][-1] = 7
        with self.assertRaisesRegex(ValueError, "Invalid exposure"):
            dispatch(rates, "upper")

    def test_box_reports(self):
        import io
        from contextlib import redirect_stdout

        from .large import box_budget
        from .large.transfer_report import HERE, archive, render

        for project in ("mixed", "graph", "numerical", "pooled"):
            with self.subTest(project=project), redirect_stdout(io.StringIO()) as out:
                render(archive(project, box=True), project, box=True)
                self.assertEqual(
                    out.getvalue(), (HERE / f"BOX_{project.upper()}.md").read_text()
                )
        with redirect_stdout(io.StringIO()) as out:
            box_budget.render()
        self.assertEqual(out.getvalue(), (HERE / "BOX_BUDGET.md").read_text())

    def test_exposure_and_split_reports(self):
        import io
        from contextlib import redirect_stdout

        from .large.transfer_report import HERE, archive, render

        for project, flags, name in (
            ("index", {"rates": True}, "EXPOSURE_INDEX.md"),
            ("numerical", {"intact": True}, "INTACT_NUMERICAL.md"),
        ):
            with self.subTest(project=project), redirect_stdout(io.StringIO()) as out:
                render(archive(project, **flags), project, **flags)
                self.assertEqual(out.getvalue(), (HERE / name).read_text())

    def test_box_corners(self):
        from fractions import Fraction

        from .large.live import dispatch

        # Enumerate all independent endpoint combinations on four files.
        rng = Random(135)
        decisions = set()
        for _ in range(20):
            profile = {}
            corners = []
            for f in "abcd":
                n = rng.randrange(1, 15)
                c = rng.randrange(5000)
                parts = [rng.randrange(2000) for _ in range(3)]
                total = sum(parts)
                a = rng.randrange(total + 1)
                profile[f] = [n, c, a, total - a, *parts]
                peak = max(2 * max(a, total - a), 3 * max(parts))
                corners.append(
                    [
                        (t + setup, setup, max(parts) + t - total + setup)
                        for t in (total, peak)
                        for setup in (50 * n, min(c, 500 * n))
                    ]
                )
            scenarios = list(product(*corners))

            def bound(scenario, split=None):
                total = sum(c[0] for c in scenario)
                if split is None:
                    return [Fraction(c[0], total) for c in scenario]
                work = total + 2 * scenario[split][1]
                longest = max(
                    c[2] if i == split else c[0] for i, c in enumerate(scenario)
                )
                return max(Fraction(work, 3 * total), Fraction(longest, total))

            scores = [max(column) for column in zip(*(bound(s) for s in scenarios))]
            order = sorted(range(4), key=scores.__getitem__, reverse=True)
            whole = max(Fraction(1, 3), max(scores))
            split = max(bound(s, order[0]) for s in scenarios)
            expected = (["abcd"[i] for i in order], split < whole)
            self.assertEqual(dispatch(profile, "box"), expected)
            self.assertEqual(dispatch(profile, "intact"), (expected[0], False))
            decisions.add(expected[1])
        self.assertEqual(decisions, {True, False})
        profile["a"][2] += 1
        with self.assertRaisesRegex(ValueError, "Invalid residue"):
            dispatch(profile, "box")

    def test_transfer_diagnostic(self):
        import io
        from contextlib import redirect_stdout

        from .large.transfer_diagnostic import initial, render
        from .large.transfer_report import HERE

        self.assertEqual(initial(("abcde", False)), initial(("bacde", False)))
        self.assertNotEqual(initial(("abcde", True)), initial(("bacde", True)))
        with redirect_stdout(io.StringIO()) as out:
            render()
        self.assertEqual(out.getvalue(), (HERE / "TRANSFER_DIAGNOSTIC.md").read_text())

    def test_import_cost_reports(self):
        import io
        from contextlib import redirect_stdout

        from .large.transfer_report import HERE, archive, render

        for project in ("graph", "numerical"):
            data = archive(project, cost=True)
            with self.subTest(project=project), redirect_stdout(io.StringIO()) as out:
                render(data, project, cost=True)
                expected = HERE / f"IMPORT_COST_{project.upper()}.md"
                self.assertEqual(out.getvalue(), expected.read_text())

    def test_cache_budget(self):
        from pathlib import Path
        from sys import implementation

        from .large.import_cache import cached, choose

        entries = {
            "wheel/b.py": [30, 7, 7],
            "wheel/a.py": [60, 0, 7],
            "wheel/c.py": [30, 7, 7],
        }
        self.assertEqual(choose(entries, "large"), ["wheel/a.py"])
        self.assertEqual(choose(entries, "shared"), ["wheel/b.py", "wheel/c.py"])
        self.assertEqual(choose(entries, "none"), [])
        self.assertEqual(choose(entries, "full"), sorted(entries))
        with self.assertRaises(ValueError):
            choose(entries, "bogus")
        self.assertEqual(
            cached(Path("/cache"), Path("/env/pkg/mod.py")),
            Path(f"/cache/env/pkg/mod.{implementation.cache_tag}.pyc"),
        )

    def test_reuse_requires_identical_source(self):
        import os
        import py_compile
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from .large.import_cache import eligible

        with TemporaryDirectory() as tmp:
            a, b, pyc = (Path(tmp) / name for name in ("a.py", "b.py", "a.pyc"))
            a.write_text("x=1")
            b.write_text("x=1")
            os.utime(b, ns=(a.stat().st_atime_ns, a.stat().st_mtime_ns))
            py_compile.compile(
                str(a),
                str(pyc),
                doraise=True,
                invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP,
            )
            self.assertTrue(eligible(pyc, a, b))
            b.write_text("x=2")
            os.utime(b, ns=(a.stat().st_atime_ns, a.stat().st_mtime_ns))
            self.assertFalse(eligible(pyc, a, b))
            b.unlink()
            self.assertFalse(eligible(pyc, a, b))
            pyc.write_bytes(b"invalid")
            self.assertFalse(eligible(pyc, a, a))

    def test_bytecode_reports(self):
        import io
        from contextlib import redirect_stdout

        from .large.bytecode_report import HERE, archive, render, verify

        for project in ("index", "mixed", "numerical"):
            data = archive(project)
            with self.subTest(project=project), redirect_stdout(io.StringIO()) as out:
                render(data, project)
                self.assertEqual(
                    out.getvalue(),
                    (HERE / f"BYTECODE_{project.upper()}.md").read_text(),
                )
        data["rows"][0]["live_all"][1]["load_ns"] = 0
        with self.assertRaisesRegex(ValueError, "Invalid read cost"):
            verify(data, "numerical")

    def test_handoff_archives(self):
        import io
        from contextlib import redirect_stdout

        from .large.bytecode_report import HERE, archive, render, verify

        for project in ("index", "graph", "numerical"):
            data = archive(project, True)
            with self.subTest(project=project), redirect_stdout(io.StringIO()) as out:
                render(data, project, True)
                self.assertEqual(
                    out.getvalue(), (HERE / f"HANDOFF_{project.upper()}.md").read_text()
                )
        data["rows"][0]["live_switch"][1]["job"]["runs"][2]["writer"] = False
        with self.assertRaisesRegex(ValueError, "Invalid writer"):
            verify(data, "numerical", True)

    def test_writer_handoff(self):
        from .large.bytecode_report import validate_cache
        from .large.bytecode_study import design

        runs = [{"startup_writer": i == 0, "writer": True} for i in range(3)]
        item = {"cache": [1, 42], "job": {"runs": runs}}
        validate_cache([item, item], "switch")
        with self.assertRaisesRegex(ValueError, "Unexpected writer switch"):
            validate_cache([item, item], "all")
        runs[1]["startup_writer"] = True
        with self.assertRaisesRegex(ValueError, "Invalid startup writer"):
            validate_cache([item, item], "switch")
        with self.assertRaisesRegex(ValueError, "No mixed"):
            design("mixed", True)

    def test_bytecode_pair(self):
        from .large.bytecode_report import validate_cache

        def item(files):
            runs = [{"writer": i == 0} for i in range(3)]
            return {"cache": [files, files * 100], "job": {"runs": runs}}

        validate_cache([item(1), item(2)], "one")
        with self.assertRaisesRegex(ValueError, "footprint"):
            validate_cache([item(2), item(1)], "one")
        with self.assertRaisesRegex(ValueError, "footprint"):
            validate_cache([item(1), item(1)], "off")
        with self.assertRaisesRegex(ValueError, "writer"):
            validate_cache([item(1), item(1)], "all")
        with self.assertRaisesRegex(ValueError, "pair"):
            validate_cache([item(1)], "one")

    def test_bytecode_accounting(self):
        from .large.bytecode_report import calibration

        source = {
            "calibration_ns": 100,
            "jobs": [{"wall_ns": 30}] * 3,
            "telemetry": [{"record": {"wall_ns": 45}}],
        }
        data = {"source": source}
        self.assertEqual(calibration(data, "index", 2, "live_one", 0), 0)
        self.assertEqual(calibration(data, "index", 2, "median_off", 0), 102)
        self.assertEqual(calibration(data, "mixed", 2, "median_all", 0), 92)
        self.assertEqual(calibration(data, "mixed", 2, "live_all", 0), 45)

    def test_fixture_dependency_closure(self):
        from .large.fixture_signal import fixtures, pattern

        names = fixtures(
            b"""
from dateutil.tz import gettz as zone
values = ["dateutil/UTC"]
derived = list(values)
@pytest.fixture(params=derived)
def indirect(): pass
@pytest.fixture(params=[zone()])
def direct(): pass
@pytest.fixture(params=["other"])
def unrelated(): pass
alias = indirect
""",
            "dateutil",
        )
        self.assertEqual(names, ["alias", "direct", "indirect"])
        match = pattern(names)
        self.assertTrue(match.search(b"def test_example(alias):"))
        self.assertFalse(match.search(b"def test_example(alias_2):"))
        self.assertIsNone(pattern([]))

    def test_dependency_feedback_checks(self):
        from .large.datetime_reference import changed
        from .large.literal_report import events

        source = {
            "ids": ["a"],
            "outcomes": [[[k, "passed", False] for k in ("setup", "call", "teardown")]],
        }
        with self.assertRaisesRegex(ValueError, "Unexpected verdict"):
            changed(
                source, [[["setup", "failed", False], ["teardown", "passed", False]]]
            )
        run = {
            "execution": ["a", "b"],
            "reports_ns": [["b", 9]],
            "setup_ns": [["a", 6]],
        }
        events(run, ["a", "b"], {"b"}, {"a"}, 5, 12)
        run["setup_ns"][0][1] = 10
        with self.assertRaisesRegex(ValueError, "Failure order"):
            events(run, ["a", "b"], {"b"}, {"a"}, 5, 12)
        run["setup_ns"] = []
        with self.assertRaisesRegex(ValueError, "Failure identity"):
            events(run, ["a", "b"], {"b"}, {"a"}, 5, 12)

    def test_fixture_reports(self):
        import io
        from contextlib import redirect_stdout

        from .large import fixture_report
        from .large.literal_report import HERE, archive, render, verify

        for project in ("series", "index", "datetime"):
            data = archive(project, True)
            with self.subTest(project=project), redirect_stdout(io.StringIO()) as out:
                render(data, project, True)
                self.assertEqual(
                    out.getvalue(), (HERE / f"FIXTURE_{project.upper()}.md").read_text()
                )
        data["rows"][1]["fixture"]["fixtures"].pop()
        with self.assertRaisesRegex(ValueError, "Fixture drift"):
            verify(data, "datetime", True)
        with redirect_stdout(io.StringIO()) as out:
            fixture_report.render()
            self.assertEqual(out.getvalue(), (HERE / "FIXTURE_COVERAGE.md").read_text())

    def test_literal_archives(self):
        import io
        from contextlib import redirect_stdout

        from .large.literal_report import HERE, archive, render, verify

        for project in ("series", "datetime"):
            data = archive(project)
            with self.subTest(project=project), redirect_stdout(io.StringIO()) as out:
                render(data, project)
                self.assertEqual(
                    out.getvalue(), (HERE / f"LITERAL_{project.upper()}.md").read_text()
                )
        data["target"]["errors"].pop()
        with self.assertRaisesRegex(ValueError, "Reference failures"):
            verify(data, "datetime")

    def test_filter_archives(self):
        import io
        from contextlib import redirect_stdout

        from .large import filter_failures, filter_study
        from .large.live import HERE

        for project in filter_study.PANELS:
            with self.subTest(project=project), redirect_stdout(io.StringIO()) as out:
                filter_study.render(filter_study.archive(project), project)
                self.assertEqual(
                    out.getvalue(), (HERE / f"FILTER_{project.upper()}.md").read_text()
                )
        with redirect_stdout(io.StringIO()) as out:
            filter_failures.render(filter_failures.archive())
            self.assertEqual(out.getvalue(), (HERE / "FILTER_FAILURES.md").read_text())

    def test_filter_reuse(self):
        import sys
        import warnings

        from .large.filter_cache import memoize

        if sys.implementation.name != "cpython" or sys.version_info[:2] != (3, 12):
            self.skipTest("Filter experiment requires CPython 3.12")

        def apply(config, cli):
            for action in (*config, *cli):
                warnings.filterwarnings(action, category=UserWarning)

        counts = [0, 0]
        cached = memoize(apply, counts)
        with warnings.catch_warnings():
            warnings.resetwarnings()
            original = warnings.filters
            for _ in range(2):
                with warnings.catch_warnings(record=True) as seen:
                    before = warnings.filters
                    cached(["ignore"], ["always"])
                    self.assertIs(warnings.filters, before)
                    warnings.warn("probe", UserWarning, stacklevel=1)
                    self.assertEqual(len(seen), 1)
                    warnings.simplefilter("error", UserWarning)
                    with self.assertRaises(UserWarning):
                        warnings.warn("probe", UserWarning, stacklevel=1)
            self.assertIs(warnings.filters, original)
            self.assertEqual(warnings.filters, [])
            self.assertEqual(counts, [1, 1])
            cached(["ignore"], [])
            warnings.simplefilter("always", RuntimeWarning)
            cached(["ignore"], [])
            self.assertEqual(counts, [1, 3])
            self.assertEqual(warnings.filters[1][2], RuntimeWarning)

    def test_filter_telemetry(self):
        from .large.filter_cache import audit_counts

        job = {"runs": [{"us": [1, 2], "filter_counts": [1, 1]}]}
        audit_counts(job, True)
        with self.assertRaisesRegex(ValueError, "Cached control"):
            audit_counts(job, False)
        job["runs"][0]["filter_counts"] = [0, 1]
        with self.assertRaisesRegex(ValueError, "Invalid filter"):
            audit_counts(job, True)

    def test_worker_budget(self):
        from .large.budget import parts

        runs = [{"process_ns": n, "us": [1]} for n in (2000, 3000, 4000)]
        job = {"wall_ns": 5000, "runs": runs}
        self.assertEqual(parts(job), (3000, 6000, 3000, 3000))
        self.assertEqual(sum(parts(job)), 3 * job["wall_ns"])
        job["wall_ns"] = 3999
        with self.assertRaisesRegex(ValueError, "Invalid worker budget"):
            parts(job)

    def test_worker_budget_report(self):
        import io
        from contextlib import redirect_stdout

        from .large.budget import render
        from .large.live import HERE

        with redirect_stdout(io.StringIO()) as out:
            render()
        self.assertEqual(out.getvalue(), (HERE / "BUDGET.md").read_text())

    def test_live_ranking(self):
        from .large.live import dispatch

        profile = {f: [3, 1, 1600, 800, 800, 800, 800] for f in "abcd"}
        profile["a"] = [3, 1, 2000, 1000, 1000, 1000, 1000]
        profile["b"][1] = 1500
        self.assertEqual(dispatch(profile, "single"), (list("abcd"), False))
        self.assertEqual(dispatch(profile, "robust")[0], list("bacd"))
        profile["a"] = [3, 150, 6000, 3000, 3000, 3000, 3000]
        self.assertTrue(dispatch(profile, "robust")[1])
        profile["a"][2:] = [9000, 0, 9000, 0, 0]
        self.assertFalse(dispatch(profile, "robust")[1])
        profile["a"][-1] = 1
        with self.assertRaisesRegex(ValueError, "Invalid residue sums"):
            dispatch(profile, "single")

    def test_live_archives(self):
        import io
        from contextlib import redirect_stdout

        from .large.live import HERE, archive, render, verify

        for project in ("index", "numerical", "pooled", "mixed", "graph"):
            data = archive(project)
            with self.subTest(project=project), redirect_stdout(io.StringIO()) as out:
                render(data, project)
                self.assertEqual(
                    out.getvalue(), (HERE / f"LIVE_{project.upper()}.md").read_text()
                )
        data["rows"][0]["robust"]["job"]["trace"].pop()
        with self.assertRaisesRegex(ValueError, "Invalid file log"):
            verify(data, "graph")

    def test_live_savings(self):
        from .large.live import compare

        self.assertEqual(compare([10] * 7, [9] * 4 + [11] * 3), (4, 0.1, -0.1, 0.1))
        with self.assertRaisesRegex(ValueError, "Incomplete pairs"):
            compare([10] * 7, [9] * 6)

    def test_chain_costs(self):
        from .large.chain import totals

        source = [{"plain": {"wall_ns": 100}, "record": {"wall_ns": 105}}]
        rows = [
            {
                "scout": {"job": {"wall_ns": 30}, "load_ns": 0},
                "learned": {"job": {"wall_ns": 20}, "load_ns": 2},
            }
        ]
        self.assertEqual(totals(rows, source, "scout"), ([100], [30], [130]))
        self.assertEqual(totals(rows, source, "learned"), ([105], [22], [127]))

    def test_chain_screen(self):
        from .large.chain import screen

        control = [100] * 4 + [1000] * 3
        self.assertEqual(screen(control, [95] * 4 + [1100] * 3), (0.05, True))
        self.assertEqual(screen(control, [96] * 4 + [800] * 3), (0.04, False))
        with self.assertRaisesRegex(ValueError, "Incomplete pairs"):
            screen(control, [1])

    def test_chain_archives(self):
        import io
        from contextlib import redirect_stdout

        from .large.chain import HERE, archive, render, verify

        for project in ("index", "numerical", "pooled", "graph"):
            data = archive(project)
            with self.subTest(project=project), redirect_stdout(io.StringIO()) as out:
                render(data, project)
                self.assertEqual(
                    out.getvalue(), (HERE / f"CHAIN_{project.upper()}.md").read_text()
                )
        data["rows"][0]["fixed"]["load_ns"] = 0
        with self.assertRaisesRegex(ValueError, "Profile load drift"):
            verify(data, "graph")

    def test_learn_archives(self):
        import io
        from contextlib import redirect_stdout

        from .large.learn_report import HERE, archive, render, verify

        for project in ("index", "numerical", "pooled", "graph"):
            data = archive(project)
            with self.subTest(project=project), redirect_stdout(io.StringIO()) as out:
                render(data, project)
                self.assertEqual(
                    out.getvalue(), (HERE / f"LEARN_{project.upper()}.md").read_text()
                )
                next(iter(data["summary"].values()))[1] += 1
                with self.assertRaisesRegex(ValueError, "Summary drift"):
                    verify(data, project)

    def test_residue_sums_match_item_placement(self):
        from random import Random

        from .large import learn, stripe

        rng = Random(2118)
        for _ in range(30):
            ids = []
            times = []
            compact = {}
            for name in "abcdef":
                values = [rng.randrange(5000) for _ in range(rng.randrange(1, 20))]
                ids.extend(f"{name}::{i}" for i in range(len(values)))
                times.extend(values)
                compact[name] = [
                    len(values),
                    50 * len(values),
                    *[sum(values[k::n]) for n in (2, 3) for k in range(n)],
                ]
            source = {"ids": ids, "samples": [{"us": times}]}
            expected = stripe.placement(source, [], "adaptive")
            for method in ("fixed", "learned"):
                self.assertEqual(learn.placement(compact, method), expected)
        compact["a"][2] += 1
        with self.assertRaisesRegex(ValueError, "residue sums"):
            learn.placement(compact, "learned")

    def test_scout_transition(self):
        from .large.stream import replay

        files = list("abcde")
        ids = ["a::t", "b::0", "b::1", "b::2", "b::3", "c::t", "d::t", "e::t"]
        runs = [
            {
                "counts": [1, 4, 1],
                "transition": int(w == 0),
                "wait_ns": 1,
                "plan_ns": 3,
                "process_ns": 20,
                "claims": [0, 1] if w == 0 else [],
                "collect_ns": [1] * [4, 1, 2][w],
            }
            for w in range(3)
        ]
        self.assertEqual(
            replay(ids, files, False, [0, 0], runs, probe=(64, 500)),
            [[0, 6, 1, 4, 7], [2], [5, 3]],
        )
        for field, value in (("transition", 3), ("counts", [1, 5, 1]), ("wait_ns", 3)):
            broken = [{**runs[0], field: value}, *runs[1:]]
            with self.assertRaisesRegex(ValueError, "Scout observation"):
                replay(ids, files, False, [0, 0], broken, probe=(64, 500))

    def test_scout_archives(self):
        import io
        from contextlib import redirect_stdout

        from .large.combined_report import HERE, archive, render

        for project in ("scout_stress", "scout_scipy", "scout_array"):
            with (
                self.subTest(project=project),
                redirect_stdout(io.StringIO()) as output,
            ):
                render(archive(project), project)
                self.assertEqual(
                    output.getvalue(),
                    (HERE / f"COMBINED_{project.upper()}.md").read_text(),
                )

    def test_fresh_archives(self):
        import io
        from contextlib import redirect_stdout

        from .large.fresh_report import HERE, archive, render, verify

        for project, filename in (("pandas", "FRESH.md"), ("scipy", "FRESH_SCIPY.md")):
            data = archive(project)
            with self.subTest(project=project), redirect_stdout(io.StringIO()) as out:
                render(data, project)
                self.assertEqual(out.getvalue(), (HERE / filename).read_text())
                data["target"]["rows"][0]["scout"]["runs"][1]["counts"][0] += 1
                with self.assertRaisesRegex(ValueError, "Scout observation"):
                    verify(data, project)

    def test_reuse_cost_reports(self):
        import io
        from contextlib import redirect_stdout

        from .large import reuse_cost, route_cost

        for render, name in (
            (reuse_cost.render, "REUSE_COST.md"),
            (route_cost.report, "ROUTE_COST.md"),
        ):
            with self.subTest(name=name), redirect_stdout(io.StringIO()) as out:
                render()
                self.assertEqual(out.getvalue(), (route_cost.HERE / name).read_text())

    def test_cached_route_checks(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from .large.route_cost import read

        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "route.json"
            expected = {"a": [0, 1], "b": [2]}
            path.write_text(json.dumps(expected))
            self.assertEqual(read(path, set(expected)), expected)
            with self.assertRaises(ValueError):
                read(path, {"a", "b", "c"})
            for owners in ([], [1], [0, 1, 3], [0, True], [0, 0, 1], [1, 0]):
                path.write_text(json.dumps({**expected, "a": owners}))
                with self.assertRaises(ValueError):
                    read(path, set(expected))

    def test_scout_publication(self):
        from tempfile import TemporaryDirectory

        from .large import pilot, scout

        with TemporaryDirectory() as base:
            log = base + "/files"
            for i, path in enumerate(scout.logs(log)):
                self.assertIsNone(scout.observe(log, block=False))
                pilot.publish(path, i + 1)
            self.assertEqual(scout.observe(log, block=False), [1, 2, 3])
            self.assertEqual(scout.observe(log, block=True), [1, 2, 3])
        self.assertFalse(scout.split(4, (32, 384)))
        self.assertTrue(scout.split(4, (64, 384)))

    def test_pilot_replay(self):
        from .large.pilot import split
        from .large.stream import replay

        files = list("abcd")
        ids = ["a::1", "a::2", "a::3", "a::4", "b::1", "c::1", "d::1"]
        self.assertFalse(split(4, (32, 384)))
        self.assertTrue(split(4, (32, 383)))
        runs = [
            {
                "pilot_count": 4,
                "wait_ns": int(w > 0),
                "plan_ns": 3,
                "process_ns": 15,
                "claims": [0] if w == 1 else [],
                "collect_ns": [2] * (1 + int(w > 0) + int(w == 1)),
            }
            for w in range(3)
        ]
        self.assertEqual(
            replay(ids, files, False, [1], runs, rule=(128, 384)),
            [[0, 3], [4, 1, 6], [5, 2]],
        )
        for run in runs[1:]:
            run["collect_ns"].pop()
        self.assertEqual(
            replay(ids, files, False, [1], runs, rule=(32, 384)),
            [[0, 1, 2, 3], [4, 6], [5]],
        )
        runs[2]["pilot_count"] = 5
        with self.assertRaisesRegex(ValueError, "observation"):
            replay(ids, files, False, [1], runs, rule=(32, 384))

    def test_pilot_archives(self):
        import io
        from contextlib import redirect_stdout

        from .large.combined_report import HERE, archive, render

        for project in (
            "pilot_giant",
            "pilot_window",
            "pilot_array",
            "pilot_scipy",
            "pilot_stress",
        ):
            with (
                self.subTest(project=project),
                redirect_stdout(io.StringIO()) as output,
            ):
                render(archive(project), project)
                self.assertEqual(
                    output.getvalue(),
                    (HERE / f"COMBINED_{project.upper()}.md").read_text(),
                )

    def test_stream_file_claims(self):
        from .large.stream import order, replay

        files = list("abcde")
        ids = ["a::0", "a::1", "a::2", "a::3", "b::0", "c::0", "d::0", "e::0"]
        values = {f: [1, 1, 1] for f in files}
        self.assertEqual(order(("x", files), values, "stream"), files)
        values["c"][2] = 3
        self.assertEqual(order(("x", files), values, "stream_top")[0], "c")
        runs = [
            {
                "claims": [0] if w == 1 else [],
                "collect_ns": [3] * (2 + (w == 1)),
                "plan_ns": 1,
                "process_ns": 15,
            }
            for w in range(3)
        ]
        self.assertEqual(
            replay(ids, files, True, [1], runs), [[0, 3, 4], [1, 5, 7], [2, 6]]
        )
        for trace in ([], [0], [1, 1], [3], [True]):
            with self.assertRaises(ValueError):
                replay(ids, files, True, trace, runs)
        runs[1]["collect_ns"][0] = 15
        with self.assertRaisesRegex(ValueError, "File claim"):
            replay(ids, files, True, [1], runs)

    def test_stream_priority_is_local(self):
        from .large.stream import prioritize, replay

        files = ["a", "b", "c", "d"]
        ids = ["a::a", "a::hit", "b::b", "c::c", "d::d", "d::hit"]
        self.assertEqual(prioritize(files, ids, "hit"), ["a", "d", "b", "c"])
        runs = [
            {
                "claims": [0] if w == 0 else [],
                "collect_ns": [2] * (1 + (w == 0)),
                "plan_ns": 1,
                "process_ns": 10,
            }
            for w in range(3)
        ]
        expected = replay(ids, files, False, [0], runs, priority="hit")
        self.assertEqual(expected, [[1, 0, 5, 4], [2], [3]])
        for w, part in enumerate(expected):
            runs[w].update(
                ids=[ids[i] for i in sorted(part)],
                outcomes=["pass"] * len(part),
                shards=[
                    ([1, 0, 3, 2] if w == 0 else [0]) if w == i else []
                    for i in range(3)
                ],
            )
        runs[0]["outcomes"][0] = "skip"
        with self.assertRaisesRegex(ValueError, "verdict drift"):
            replay(
                ids,
                files,
                False,
                [0],
                runs,
                {"outcomes": ["pass"] * len(ids)},
                priority="hit",
            )

    def test_stream_failure_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.stream_failure import HERE, archive, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(
            report.getvalue(), (HERE / "STREAM_FAILURE_RESULTS.md").read_text()
        )
        runs = data["rows"][0]["hint"]["runs"]
        failing = next(r for r in runs if r["reports_ns"])
        failing["reports_ns"][0][0] = "wrong"
        with (
            redirect_stdout(io.StringIO()),
            self.assertRaisesRegex(ValueError, "Failure identity"),
        ):
            render(data)

    def test_id_cost_archive(self):
        import gzip
        import io
        import json
        from contextlib import redirect_stdout

        from .large.id_cost import HERE, report, threshold

        self.assertEqual(threshold(12, 4), 4)
        self.assertEqual(threshold(12, 5), 3)
        self.assertIsNone(threshold(12, 0))
        with gzip.open(HERE / "id_cost.json.gz", "rt") as f:
            data = json.load(f)
        with redirect_stdout(io.StringIO()) as output:
            report(data)
        self.assertEqual(output.getvalue(), (HERE / "ID_COST.md").read_text())
        data["ids"].pop()
        with self.assertRaisesRegex(ValueError, "Invalid ID"):
            report(data)

    def test_stream_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.combined_report import HERE, archive, render

        for project in ("stream", "giant", "flow"):
            data = archive(project)
            with redirect_stdout(io.StringIO()) as report:
                render(data, project)
            self.assertEqual(
                report.getvalue(), (HERE / f"COMBINED_{project.upper()}.md").read_text()
            )

    def test_transfer_stripe_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.combined import histories
        from .large.combined_report import HERE, archive, render

        data = archive("transfer")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "transfer")
        self.assertEqual(report.getvalue(), (HERE / "COMBINED_TRANSFER.md").read_text())
        source = set(histories("transfer")[1][2]["ids"])
        target = set(data["oracles"][2]["ids"])
        self.assertTrue(source < target)
        self.assertEqual(len(target - source), 170)

    def test_cold_stripe_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.combined_report import HERE, archive, render

        data = archive("cold_stripe")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "cold_stripe")
        self.assertEqual(
            report.getvalue(), (HERE / "COMBINED_COLD_STRIPE.md").read_text()
        )

    def test_stripe_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.combined_report import HERE, archive, render

        data = archive("stripe")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "stripe")
        self.assertEqual(report.getvalue(), (HERE / "COMBINED_STRIPE.md").read_text())
        routes = data["rows"][0]["adaptive"]["jobs"][0]["routes"]
        self.assertEqual(max(map(len, routes.values())), 2)

    def test_registry_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.combined_report import HERE, archive, render

        data = archive("registry")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "registry")
        self.assertEqual(report.getvalue(), (HERE / "COMBINED_REGISTRY.md").read_text())

    def test_large_pooled_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.combined_report import HERE, archive, render

        data = archive("large")
        with redirect_stdout(io.StringIO()) as report:
            render(data, "large")
        self.assertEqual(report.getvalue(), (HERE / "COMBINED_LARGE.md").read_text())
        left, right, merged = data["oracles"]
        original = left["ids"] + right["ids"]
        extra = set(merged["ids"]) - set(original)
        self.assertEqual(len(extra), 1)
        self.assertTrue(
            next(iter(extra)).endswith("test_setitem_with_ea_name[decimal]")
        )
        self.assertEqual([n for n in merged["ids"] if n not in extra], original)

    def test_constrained_prefix_archive(self):
        import io
        from contextlib import redirect_stdout

        from .large.prefix_report import HERE, archive, render

        data = archive()
        with redirect_stdout(io.StringIO()) as report:
            render(data)
        self.assertEqual(report.getvalue(), (HERE / "PREFIX_RESULTS.md").read_text())
        runs = data["rows"][0]["prefix_first"]["runs"]
        next(run for run in runs if run["reports_ns"])["reports_ns"].pop()
        with self.assertRaisesRegex(ValueError, "Failure identity drift"):
            render(data)
