# D82 · dispatch files before the first failure

Replay D33's known pandas dateutil failures with D74's environment
and checks. D74 knew two historical files contained dateutil in
test IDs. Test whether collecting those files first can reduce
detection time. This is a mechanism test on previously observed
failures. It cannot establish regression prediction.

Order by descending target file bytes. After each whole file,
claim another as in D79. Compare unprioritized dispatch, stable
dateutil ID priority within each file and the same priority plus
moving files with matching historical IDs first (hint). The latter
uses only source IDs for the file signal and pays full historical
calibration and loading from scratch. Other dispatch variants
use no history. Charge scheduling from before reading sizes.
Validate exact phases, claims, execution order, failure identities
and report timestamps. Run through completion.

Shuffle median hybrid, median_first, bytes, bytes_first, D74
prefix_first, dispatch, local and hint over seven blocks with seed
2107. Require four wins and 5% lower paired median warm detection
against every control and at most 5% higher paired median complete
wall versus bytes_first to favor hint. Include cold costs.
