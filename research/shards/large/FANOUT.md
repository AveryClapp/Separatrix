# D181 · cold affinity on eight new scikit-learn files

Freeze a new panel after reading its test sources and before
measuring those files. Use scikit-learn 1.8.0 to 1.9.0 with
the installed D40 and D49 target environments respectively.
The files are disjoint from D179–180, selected to exercise
parallel jobs and include an apparent false positive. This is
a deliberately chosen stress case. The pattern under test was
chosen with access to these sources.

Use the following manifest in this order, relative to sklearn.

* neighbors/tests/test_kd_tree.py
* manifold/tests/test_mds.py
* cluster/tests/test_mean_shift.py
* covariance/tests/test_graphical_lasso.py
* neighbors/tests/test_ball_tree.py
* cluster/tests/test_affinity_propagation.py
* cluster/tests/test_dbscan.py
* covariance/tests/test_covariance.py

Generate independent serial phase references on both releases.
Run three byte-routed calibration jobs on the older release.
On the newer release run seven shuffled blocks, seed 10181.
Compare individual hybrid, static bytes, live bytes, D179 cold
grouping and a syntax-aware group. For the latter, parse calls
with a literal integer n_jobs greater than one. Exclude dynamic
expressions, serial requests and other text. Keep the group
in manifest order and all other files in decreasing byte order.
Charge parsing and profiles, run all cases and retain full
coverage, phase, worker, claim, seed and timing checks. No
designated failures. Require four wins and 5% paired median
warm savings against each of the first three arms and 2% against
cold grouping. Report scratch with calibration. The group is
only a scheduling hint and cannot establish actual reuse.
