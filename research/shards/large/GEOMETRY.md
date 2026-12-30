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
