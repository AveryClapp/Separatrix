"""D75. Keep imports that generate tests on the consumer worker."""

from .route import positions

PROVIDER = "tests/extension/decimal/test_decimal.py"
CONSUMER = "tests/frame/indexing/test_setitem.py"
EXTRA = CONSUMER + "::TestDataFrameSetItem::test_setitem_with_ea_name[decimal]"


def bound(source):
    groups = positions(source["ids"])
    names = list(groups)
    if names.index(PROVIDER) >= names.index(CONSUMER) or len(names) < 4:
        raise ValueError("Invalid registration order")
    times = source["samples"][0]["us"]
    weights = {f: sum(times[i] + 50 for i in g) for f, g in groups.items()}
    weights[PROVIDER] += weights.pop(CONSUMER)
    loads = [0, 0, 0]
    routes = {}
    for f in sorted(weights, key=lambda f: -weights[f]):
        w = loads.index(min(loads))
        routes[f] = [w]
        loads[w] += weights[f]
    routes[CONSUMER] = routes[PROVIDER]
    return routes


def subset(panel, routes):
    (worker,) = routes[CONSUMER]
    return [f for f in panel[1] if worker in routes[f]]


def check_missing(ids, files, observed):
    expected = [n for n in ids if n.split("::", 1)[0] in files]
    if (
        PROVIDER in files
        or EXTRA not in expected
        or observed != [n for n in expected if n != EXTRA]
    ):
        raise ValueError("Unexpected registration difference")
