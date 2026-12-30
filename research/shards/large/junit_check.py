"""Validate the on-disk xunit2 artifact against the worker phase ledger."""

from time import perf_counter_ns
from xml.etree import ElementTree


def check(path, phases, times, evidence):
    start = perf_counter_ns()
    from _pytest.junitxml import bin_xml_escape, mangle_test_address

    (suite,) = ElementTree.parse(path).getroot().findall("testsuite")
    total = len(phases)
    cases = suite.findall("testcase")
    if len(cases) != total or int(suite.attrib["tests"]) != total:
        raise ValueError("JUnit cardinality drift")
    counts = {"failures": 0, "errors": 0, "skipped": 0}
    for case, (node, events) in zip(cases, phases.items()):
        names = mangle_test_address(node)
        if case.attrib["classname"] != ".".join(names[:-1]) or case.attrib[
            "name"
        ] != bin_xml_escape(names[-1]):
            raise ValueError("JUnit identity drift")
        duration = float(case.attrib["time"])
        if not 0 <= duration or abs(duration * 1e6 - times[node]) > 502:
            raise ValueError("JUnit timing drift")
        expected = []
        for phase, outcome, _ in events:
            if outcome == "failed":
                expected.append("failure" if phase == "call" else "error")
            elif outcome == "skipped":
                expected.append("skipped")
        actual = [v.tag for v in case if v.tag != "properties"]
        if actual != expected:
            raise ValueError("JUnit outcome drift")
        for tag in actual:
            counts[tag if tag == "skipped" else tag + "s"] += 1
    if any(int(suite.attrib[key]) != value for key, value in counts.items()):
        raise ValueError("JUnit aggregate drift")
    return {**evidence, "cases": total, **counts, "check_ns": perf_counter_ns() - start}


def audit(row, outcomes):
    for arm, item in row.items():
        for shard, run in zip(item["job"]["shards"], item["job"]["runs"]):
            expected = {"errors": 0, "skipped": 0, "failures": 0}
            for i in shard:
                for phase, status, _ in outcomes[i]:
                    if status == "failed":
                        expected["failures" if phase == "call" else "errors"] += 1
                    elif status == "skipped":
                        expected["skipped"] += 1
            state = run["junit"]
            if (
                state["mode"] != arm.split("_")[1]
                or state["cases"] != len(run["us"])
                or any(state[k] != v for k, v in expected.items())
                or any(
                    type(state[k]) is not int or state[k] < 0
                    for k in (
                        "cases",
                        "skipped",
                        "errors",
                        "failures",
                        "fused",
                        "check_ns",
                    )
                )
                or state["fused"]
                + state["failures"]
                + state["errors"]
                + state["skipped"]
                > state["cases"]
                or (state["mode"] == "stock" and state["fused"] != 0)
                or not state["check_ns"]
            ):
                raise ValueError("Invalid JUnit evidence")
        if arm.endswith("_fused") and not any(
            r["junit"]["fused"] for r in item["job"]["runs"]
        ):
            raise ValueError("Inactive fusion")
