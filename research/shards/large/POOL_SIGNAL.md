# D178 · discover potential process reuse from test files

D49's manual pair beat hybrid on scikit-learn 1.9.0. D50 saved
time on expensive new scoring cases but lost on matched cases.
Try a broader affinity signal without using target durations or
new case names at dispatch. This is a retrospective experiment.
The rule was chosen after inspecting these files and prior timing
results. Success would require replication on a new project.

## Protocol frozen before new timing

Reuse D49's verified three byte-routed profiles of scikit-learn
1.8.0. For every target file count literal occurrences of n_jobs.
Group all positive files into a single indivisible unit, unless
this leaves fewer than three units. Apply D40's worst-scenario
greedy placement, summing grouped costs within each observation.
This treats an unknown shared setup as potentially expensive
enough to avoid duplicating. Text can match unused arguments
and unrelated code. The signal is specific to this Python API.
The experiment does not observe pool startup directly.

Compare individual hybrid, byte routing, ungrouped D40, D40's
manual pair and the signal group in that order before shuffling
each of seven blocks with seed 10178. Keep D49's environments,
seeds, worker isolation, complete execution and phase checks.
Revalidate the 1.9.0 serial ledger first. Charge profile reads
on every use, group discovery inside routing and prior calibration
in scratch. Report warm wall, worker sums, process spread, phase
time on unmatched IDs, flag counts and assignment. Require four
wins and 5% paired median warm savings over each control. No
designated failures. Keep misses.

## Reproduction

Use the [D49 target environment](QUEUE_SKLEARN.md) and its
archived history. Target execution checks the serial reference
and each worker's complete selection against the recorded phase
patterns. Offline replay rebuilds source calibration vectors,
reconstructs each assignment and checks coverage, timing and
consistency of the recorded signal counts. The target wheel is
required to remeasure file contents.

```sh
build/sk-1.9.0/bin/python -m research.shards.large.pool_signal build/d178.json
python3 -m research.shards.large.pool_signal
```

The first command measures a new run at an unused path. The
second audits the checked-in archive. The scratch profile cost
uses the three archived jobs plus fresh extraction and writing.
It excludes serial oracles, which serve only as validation.

## Result

[All 35 jobs](POOL_SIGNAL_RESULTS.md) matched 3,851 verdicts.
The four-file signal group saved 6.56% against individual hybrid
and 5.49% against bytes in seven wins each. It saved only 1.26%
against ungrouped placement and lost 3.20% against the manual
pair. Signal summed phase time exceeded the manual pair by about
1.13 s at the median. Bytes remained fastest from scratch at
9.69 s versus 35.74 s for the signal with prior calibration.
Keep the manual pair as a strong control on this panel.
