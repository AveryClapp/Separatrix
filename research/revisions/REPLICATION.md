# D2 · independent edits under shared execution

Follow-up fixed after D1 and before D2. This is a deliberately adversarial
test of external validity. Keep every D1 estimator, decision threshold,
tie rule, LLVM setting and budget. Reuse its six-cluster bootstrap, now
resampling edited kernels. Freeze the harness in Git before measuring.

Replace routing by a single input driving all six integer kernels. Print all
six independent results with no data-dependent postprocessing. Adjacent
pairs cover integers 0 through 64. Include a clamp, tariff, pulse window,
quantizer, cyclic signal and piecewise ramp. Each kernel receives four
edits: a one-step predicate shift, a constant output offset applied on one
branch, an equivalent predicate and an extra redundant branch. Require 12
changed and 12 identical stdout cases and a zero identical rebuild. No
sample exclusions. These are new fixtures, not a second independent project.

Expectation: an arithmetic error with no downstream consumer can leave
sensitivity unchanged. Independent kernels called in sequence can have strong
trace adjacency despite having no data dependency. A minimum cut may pull
in irrelevant neighbors. A D1a pass followed by a D2a failure restricts CI
to reporting observed shifts only. A D1b failure keeps the cut experimental
regardless of D2. No re-fitting.
