# D114–115 · prioritize dependency mentions from current file bytes

D82 improved detection on the three known pandas failures, but
D83 found a separate collection to get historical IDs unaffordable
on the first job. Test a cold signal from the changed dependency
name alone. Freeze the rule before examining file matches.

Stream whole files as in D82. Stable sort descending byte size
within each of two groups, files containing the exact bytes
`dateutil` first, then all others. Give matching node IDs priority
within each file. Include reading all file bytes in planning.
No failed node names, target outcomes or saved profiles may enter
this policy. A literal can occur in comments, and parameterized
fixtures can inject names without any literal in the file.

D114 repeats D82 with individual hybrid, bytes, bytes_first, local,
hint and literal in seven shuffled blocks (seed 3108). Use D82's
oracle and all its checks. D115 tests transfer to all test_*.py
modules immediately inside tests/indexes/datetimes,
tests/scalar/timestamp and tests/arrays/datetimes on the same
pandas wheel. Sort paths lexically. These are held out from the
D82 failure panel. Use the same six arms, seed 3109, with fresh
D32R source profiles and serial target references. Keep the same
three workers. Verify ordered IDs and complete phases, ensure
every new failure is a passed source call that fails on the target,
and repeat the full target serial reference before benchmarking.
Reject any other change or unstable failure set. Retain a negative
discovery result if the suite has no eligible failures.

Report first failed call and full wall, including scratch costs.
Require at least four wins and 5% lower paired median detection
against bytes_first and local, with no more than 5% median wall
regression against either on both panels. Compare to hint on warm
and cold time separately. No early stop. The same version change
is shared across both panels, so this tests suite transfer only.
