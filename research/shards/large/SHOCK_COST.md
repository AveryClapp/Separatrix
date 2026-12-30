# D57 · price the extra collections before sharing

D55 and D56 showed that improved balance can cost more than it
saves. Freeze this alternative before timing a fresh pandas holdout.
For each D55 proxy normalize file weights to unit total. Simulate a
single file taking triple its estimated time, including the nominal
case. For each candidate route and scenario score the larger of

* the heaviest private worker load, and
* total work divided by three, assuming perfectly divisible shared work.

Add one quarter of the nominal shared mass to that maximum as a
replication cost. This is a fixed heuristic representing two extra
collections per shared file. The execution term is a lower bound in
the divisible model. Batch granularity, setup and fixture repetition
can all raise actual wall time. The penalty is an assumption, not an
estimate from target runs. Minimize worst score across all scenarios,
breaking ties toward less sharing. Test zero through three files,
in D55 peak order with the same private blend placement. Zero uses
plain static execution. Otherwise use the same FIFO claims of eight.
No reference IDs or history enter the decision.

Use previously unused pandas tests under tests/FOLDER/test_NAME.py
in this order, with D32R environments for 2.3.2 → 2.3.3.

* dtypes — common concat dtypes generic inference missing
* dtypes/cast — can_hold_element construct_from_scalar construct_ndarray construct_object_arr dict_compat downcast find_common_type infer_datetimelike infer_dtype maybe_box_native promote
* strings — api case_justify cat extract find_replace get_dummies split_partition string_array strings
* tools — to_datetime to_numeric to_time to_timedelta

Use all [D55 controls and checks](SLACK.md), adding priced last
before shuffling seven blocks with seed 2082. Charge all selection,
routing and validation. No designated failures. Require four wins
and at least 5% lower paired median wall against each history-free
alternative to favor priced. Report warm individual hybrid and
whole-file LPT separately. Preserve upstream skips and abort on
unexpected results.

## D58 · holdout with different routing decisions

D57's three history-free queue rules chose the same file by inspection
of static features. For a test that distinguishes them, select all 40
test_*.py files recursively under pandas tests/arithmetic and tests/scalar
in lexicographic path order. Freeze before measuring any of their
timings. Selection used source features to find disagreement, so this
is a conditional test. Single shares datetime64, slack adds timedelta64,
and priced also shares numeric. Keep D57's code, release pair, comparisons
and decision criterion fixed. Use seed 2083.

## D57 result

[All 91 timed jobs](SLACK_CONVERSION.md) matched the 11,366-item
serial reference, including 1,090 skips or expected failures and
170 IDs absent on 2.3.2. Priced took 2,187 ms, including 3.37 ms
of routing. It beat warm individual hybrid 7/7 at 1.162×, collecting
13,322 entries versus 34,098. Warm whole-file LPT won 7/7 against
priced and took 1,997 ms, plus 6,310 ms calibration and 8 ms loading
when starting from scratch.

The cold criterion failed. Priced beat bytes by only 1.005× and
all three cold partial queues shared just test_to_datetime.py.
Their timing differences cannot establish a placement advantage.
D58 tests the conditional case where the three rules disagree.

## Reproduction

Use [the D55 commands](SLACK.md#reproduction) with panel set to
conversion for D57 or arithmetic for D58. The stress score can
be computed in linear time for each route. Each worker's worst
private load adds twice its largest private file. The worst total
adds twice the largest file overall. Maximization over scenarios
commutes with taking the maximum of these terms. The unit tests
compare this shortcut with exhaustive enumeration.
