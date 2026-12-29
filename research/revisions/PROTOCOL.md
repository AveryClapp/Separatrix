# Paired revision sensitivity and graph-cut scheduling

Protocol D1, fixed before collecting any scores. Parent is Separatrix 35e3d98.
Two questions have different information budgets. Diagnostics can use both
traces. A scheduler must choose its tests before seeing any head traces.

## Hypotheses and estimands

For revision r, input pair (x, y), and function f, take Separatrix's existing
bucketed outgoing edge multiset. Let d(r,f) be the sum of absolute changes
in those edge counts from x to y, divided by the sum of per-edge maxima,
restricted to edges originating in f. Define 0/0 as zero. This bounded
local distance includes non-visits. Compute it within each build, then align
by exact LLVM symbol in a single module. Never compare numeric block IDs
between builds. Report unmatched symbols separately.

* D1a. A functional regression changes the response to nearby inputs more
  often than an equivalent edit. Primary revision score is the maximum over
  aligned functions of mean |d(head,f) − d(base,f)|. Also report signed
  mean change per function and paired bootstrap intervals (1,000 resamples
  of input pairs, fixed seed 42, 2.5 and 97.5 percentiles). Compare with
  maximum mean head d and maximum absolute change in function reach rates.
  Same signed averages can conceal moved boundaries. Conversely a pure
  value change can leave every trace unchanged, and redundant branches
  can alter traces without altering results.
* D1b. Function body hashes plus a minimum cut on baseline transitions
  can prioritize a small test budget. A compartment is one LLVM function.
  Hash its debug-free IR definition with SHA-256 as a change hint. A hit
  cannot prove equivalence (e.g. globals). Pin changed baseline functions
  to the source. Connect each pair of functions seen consecutively in a
  baseline trace with undirected weight round(100 × number of input pairs
  exhibiting that crossing / number visiting either endpoint). Pay 45 per
  selected function to the sink. Minimize the sum of boundary weights plus
  inclusion costs by s-t cut, choosing the minimal source side on ties.
  This regularizes a local region. It does not solve a cardinality constraint.
  Rank pairs by descending sum of baseline d over the region, then changed
  function coverage count. Sample ties uniformly without replacement.
  Compare with coverage of changed functions alone, the same score restricted
  to changed functions (no cut), and uniform selection. Use exact probability
  of at least one output mismatch at budgets 1, **4** (primary), and 8 pairs.
  Neither labels nor head trajectories participate in ranking.

## Controlled experiment

One deterministic integer C pipeline with six disjoint routing cases and
different branch predicates, helper calls and shared postprocessing. For each
route change only its decision function. Regressions move a boundary, add a
rare wrong result, or change an arithmetic result with no intentional new
branch. Controls preserve semantics by rewriting the predicate, adding an
equivalent branch, or reordering arithmetic. Six routes × six edits = 36
comparisons. Also run an independent identical rebuild. Compile at -O0 with
LLVM 21. The corpus exhausts 16 adjacent integer pairs per route, (0,1)
through (15,16). A pair detects a change if either stdout differs. Require
every regression to change at least one sampled result and all controls to
agree on the full domain. Halt on a label violation, missing trace, truncated
trace, invalid node, timeout, or nonzero exit. Never drop failed examples.

Compute tie-aware AUROC across the 36 edits and per-class scores. Average
detection probabilities equally over the 18 regressions. For between-method
differences bootstrap the six routes as whole clusters (2,000 resamples,
seed 42, percentile intervals). Adjacent pairs share inputs. Treat pair
intervals as descriptive resampling diagnostics only, and cluster intervals
as exploratory given six related routes. There is no representative sampling
of production projects.

Advance D1a only if identical rebuild score is zero, AUROC ≥ 0.75 and its
difference from each baseline has a strictly positive lower interval bound.
Advance D1b only if mean detection at four pairs beats both changed coverage
and no-cut by ≥ 0.05 with strictly positive lower bounds against both.
Publish negative results. No tuning on these labels. Even a pass warrants
replication on independent projects before any gate. Ship a report-only CI
comparison, keeping failed methods explicitly experimental. Run all tests.

## Context

[Ekstazi](https://mir.cs.illinois.edu/~marinov/publications/GligoricETAL15EkstaziDemo.pdf)
motivates a dependency baseline. [Kolmogorov and Zabih](https://www.robots.ox.ac.uk/~cvrg/trinity2005/kolmogorov_zabih_pami04.pdf)
give the graph-cut background. Results from Separatrix Phase B and C concern
single-version localization. This experiment concerns revision discrimination
and scheduling, with no projected effect size inferred from earlier AUCs.
