# When does faster test feedback become faster continuous integration?

[Six-page research note](study.pdf) · [Typst source](study.typ) · [Table values](numbers.json)

This repository preprint reports a negative result for universal 1,000× reuse.
Two unchanged resident jobs exceeded the threshold. A mixed sequence reached
2.35× and four projected command sequences reached 4.15–7.14×. The initial
test ordering study measures a different endpoint, time to first failure.
The manuscript has not undergone external peer review.

## Evidence map

| Study | Question | Frozen design | Observations |
|---|---|---|---|
| D3 | How quickly did pytest report a failure? | [14ff3f9](../history/PROTOCOL.md) | [196 processes](../history/results.json) |
| D4 | What does scanning files cost? | [027947a](../speed/PROTOCOL.md) | [120 dispatches](../speed/results.json) |
| D5 | What changes with immutable inputs? | [f29776b](../speed/SNAPSHOTS.md) | [80 dispatches](../speed/snapshots.json) |
| D6 | How does reuse behave across programs? | [3debccf](../domains/PROTOCOL.md) | [168 pairs](../domains/results.json) |
| D7 | Does learned grouping save actual time? | [9ee5476](../domains/LIVE.md) | [168 triples](../domains/live.json) |

D5 and D7 are exploratory follow-ups. The D6 entropy diagnostic over layouts
also followed the design freeze. The histories and synthetic mappings do not
supply independent estimates of the speed of hosted CI.

## Offline review

From the repository root, use CPython 3.12. No network or third-party packages
are needed to regenerate paper tables or run the research checks.

```sh
python3 -m unittest research.history.test_order research.speed.test_speed research.domains.test_domains
python3 -m research.paper.numbers | diff - research/paper/numbers.json
python3 -m research.speed.partition
python3 -m research.domains.report
python3 -m research.domains.live_report
```

To build the PDF, install the Python Typst binding separately. The reference
render used 0.15.2 with its bundled Libertinus Serif. The tables and the plot
use numbers.json. Prose is editorial and must be reviewed if changing data.

```sh
uv run --no-project --with typst==0.15.2 python -c 'import typst; typst.compile("research/paper/study.typ", output="study.pdf")'
```

For new measurements, use an isolated checkout. Follow the separate setup for
[historical tests](../history/README.md), [job reuse](../speed/README.md)
and [command workloads](../domains/README.md). New runs can replace archived
data when replaying D3. Preserve the reference records for comparison.
