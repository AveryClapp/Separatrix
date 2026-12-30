# D47 · transfer joint assignment to SciPy

Freeze before measuring three previously unused SciPy suites. Use D23
source and target wheels, including the NumPy version change. Keep the
D46 three-worker protocol, independent references, calibration, checks
and accounting. Apply legacy per-ID seeding and worker isolation.
No known failures are designated. Retain all skips and reject unexpected
outcomes. Use FOLDER/tests/test_NAME.py in this order.

* cluster — disjoint_set hierarchy vq
* spatial — _procrustes distance hausdorff kdtree slerp spherical_voronoi
* interpolate — bary_rational bsplines fitpack fitpack2 interpnd
  interpolate ndgriddata pade polyint rbf

D46's first-profile variant won warm. Move joint_one to the end of
the D46 starting order, keeping all other methods in relative order.
Use seven shuffled blocks with seed 2072. Require four wins and at
least 5% lower paired median warm wall versus every control to favor
joint_one. Compare all joint variants with individual hybrid and
report which files actually split. If the threshold never fires, treat
the trial as evidence about the whole-file fallback only.

## Results

[All 77 jobs](GEOMETRY_RESULTS.md) matched the 2,045-item independent
reference including 17 skips or expected failures. All joint variants
split test_distance.py and lost every block to individual hybrid.
The first-profile rule took 6.91 s warm versus 6.35 s for hybrid and
5.88 s for protocol beam. Cyclic won from scratch at 6.09 s. A single
prior job cost 5.03 s versus 15.03 s for three.

Timing history missed an important source of imbalance. Of the target
IDs, 173 (8.5%) were absent from the prior release. They accounted
for a median 27.1% of summed phase time under joint_one. One worker
received 3.02 s of this unseen work versus 0.15 and 0.01 s on the
others. One new spline test alone took 1.54 s. These are post-run
diagnostics. They motivate testing whether workers can share new tests
without incurring full collection costs. An unmatched ID can also mean
a rename or parameter change. The experiment changes both NumPy and
SciPy, so it cannot isolate either release's contribution.

## Reproduction

Follow [D23](TRANSFER.md) to install the two pinned environments.
Use a fresh result directory. The last command reproduces the
report from the archive without running the upstream suites.

```sh
build/d23-old/bin/python -m research.shards.large.geometry build/geometry-local
build/d23-new/bin/python -m research.shards.large.geometry build/geometry-local
python3 -m research.shards.large.geometry_report build/geometry-local
python3 -m research.shards.large.geometry_report | diff - research/shards/large/GEOMETRY_RESULTS.md
```
