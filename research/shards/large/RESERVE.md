# D52 and D53 · a shared queue for one file

Freeze both trials before measurement. The D51 family queue nearly
eliminated worker finish gaps, but each worker collected everything.
Test whether a small shared queue absorbs load uncertainty with less
duplicate collection.

Choose one file using source protocol durations only. In each scenario
subtract its longest test from its total, then take the minimum across
scenarios. Subtract 100 µs per item for two extra collections. Choose
the maximum score, breaking ties by manifest order. The subtraction
discounts work that cannot move once the slowest item begins. This
heuristic does not guarantee a balanced finish. Always select one file.
Apply D40's scenario placement to all other files, which stay intact.

Each worker runs its private files in manifest order, then pulls from
the shared file using D48 novelty batches on the first observation.
End fixture scope between private work and the first claim. Replicas
must agree on the ordered shared queue. Require exact ownership,
order, coverage, verdicts and claim logs, independent serial references,
upstream skips and three isolated workers. Reject unexpected failures.
No known failure is designated.

Compare D36's six controls then D46 joint_one, D48 novelty, fixed
(the same three-scenario route with cyclic assignment inside the
shared file), reserve_one (first observation for all choices) and
reserve (three scenarios for file choices). Use seven shuffled blocks.
Charge preparation, routing, publication, planning, claims, execution
and checks. First use adds full profile loading and reconstruction.
Scratch adds one source job for joint_one, novelty and reserve_one,
three for other profiled methods, none for bytes or cyclic. Require
four wins and at least 5% lower paired median warm wall against all
controls to favor reserve on each panel. Also compare both reserve
policies with individual hybrid and novelty.

* D52 uses D51's known SciPy 1.16.0 → 1.17.0 transfer, seed 2077.
* D53 uses the D44R NumPy panel including the masked-records worker
  import. Use 2.3.2 → 2.3.3 with SciPy 1.15.2 fixed and D22's other
  pins, seed 2078. The target release is new. Keep all parameters
  fixed after D52.

## D52 results

[All 77 SciPy jobs](RESERVE_SCIPY.md) matched the independent 2,221-item
reference, including 17 skips or expected failures. Both policies
shared test_distance.py. This cut collection from 6,663 entries in
the full queue to 3,137. The three-profile policy beat individual hybrid
7/7 at 1.095× and the full novelty queue 7/7 at 1.101×. With identical
file placement it beat static cyclic assignment 7/7 at 1.037×. The
median worker duration spread fell from 795 ms with static assignment
to 32 ms with claims. The latter cost 0.65 ms summed across workers.

Reserve had the lowest median warm time at 5.21 s. Paired comparisons
tell a more cautious story. It beat whole-file LPT in only three blocks
and its one-profile variant in two. The adoption criterion failed.
One job of history cost 7.29 s and three cost 21.92 s. Cyclic won from
scratch at 6.66 s. This panel was known before the experiment.

### D52 reproduction

Use the [D51 environments](FAMILY.md) and a fresh result path on one
POSIX host. The final command replays recorded ownership offline.

```sh
build/family-1.16.0/bin/python -m research.shards.large.reserve scipy build/reserve-sci
build/family-1.17.0/bin/python -m research.shards.large.reserve scipy build/reserve-sci
python3 -m research.shards.large.reserve_report scipy build/reserve-sci
python3 -m research.shards.large.reserve_report scipy | diff - research/shards/large/RESERVE_SCIPY.md
```

## D53 results

[All 77 NumPy jobs](RESERVE_NUMPY.md) preserved 5,583 items on the
held-out release, including six skips or expected failures and 30 new
IDs. Sharing only test_linalg.py cut collection from 16,749 to 6,523
entries. Reserve beat individual hybrid 7/7 at 1.067× and the full
novelty queue 7/7 at 1.132×. The identical file route with static
assignment lost all seven blocks to reserve, a paired median 1.095×
speedup for dynamic assignment. The median worker duration spread
fell from 1.18 s to 79 ms.

Reserve had the lowest median warm wall at 3.43 s, but its paired
advantage over joint_one and reserve_one was just 1.003× each.
It missed the adoption rule. Reserve_one beat hybrid 7/7 at 1.083×
with 5.08 s of calibration versus 14.93 s for three observations.
Cyclic won from scratch at 4.10 s. The two panels support a benefit
from sharing a file dynamically compared with the same fixed map.
They give little reason to collect three profiles specifically for
this policy. Both use three local workers and a shared POSIX lock.
No assertion about hosted performance follows from these timings.

### D53 reproduction

Use a fresh directory. The D44R masked-records import runs on each
parallel worker. The last command verifies the archive offline.

```sh
for v in 2.3.2 2.3.3; do
  uv venv --python 3.12.16 "build/reserve-$v"
  sed "s/numpy==2.2.5/numpy==$v/" research/shards/large/requirements.txt > "build/reserve-$v.txt"
  uv pip install --python "build/reserve-$v/bin/python" -r "build/reserve-$v.txt"
  "build/reserve-$v/bin/python" -m research.shards.large.reserve numpy build/reserve-np
done
python3 -m research.shards.large.reserve_report numpy build/reserve-np
python3 -m research.shards.large.reserve_report numpy | diff - research/shards/large/RESERVE_NUMPY.md
```

## D54 feedback protocol

Freeze before replaying D33's three known failures with partial
collection. Use D42's eight controls and timing rules, followed by
reserve and reserve_first. Use the same archived three serial source
profiles as D42. Shuffle seven blocks with seed 2079. Keep the three
required failures and verify every phase, worker claim and test order.
Time the first failed call report from job start and run to completion.
The shared file chosen from history is test_convert_dtypes.py. All
dateutil IDs occur in private files. Apply D42's dependency-first
stable partition to those private files in reserve_first, leaving the
shared queue unchanged. No failing outcome enters planning.

Compare reserve_first against every control by paired detection time,
requiring at least four wins and 5% lower paired median detection for
adoption. Report complete wall and scratch times. This known failure
replay cannot assess blind prediction.

## D54 results

[All 70 jobs](RESERVE_FEEDBACK.md) ran the full 2,848-item suite
and reproduced exactly the three expected failures. Median first
detection fell from 1,034 to 906 ms with dependency priority on
private files. Reserve_first beat individual hybrid in all seven blocks
at 1.385×, or 1.146× with the same priority rule on hybrid. It lost
all seven blocks to byte placement with priority, which detected failure
in 860 ms and needed no calibration. The adoption criterion failed.

The prioritized partial queue finished in 1,448 ms warm, close to
prioritized robust placement at 1,431 ms. Three archived profiles
added 9.83 s from scratch. These are worker report times on a known
dependency regression. No failing case fell inside the shared file.

### D54 reproduction

Use the [D33 environment](DATEUTIL.md) and a new output file. The
last command checks the committed ownership and failure traces.

```sh
build/d33-env/bin/python -m research.shards.large.reserve_feedback build/partial-feedback.json
python3 -m research.shards.large.reserve_feedback_report build/partial-feedback.json
python3 -m research.shards.large.reserve_feedback_report | diff - research/shards/large/RESERVE_FEEDBACK.md
```
