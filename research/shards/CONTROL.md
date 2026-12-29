# D20 · does exact placement help once the cuts are fixed?

Repeat the D19 five-parent calibration from scratch. Use seven paired
blocks with seed 2045 and three workers. Charge planning and execution
as in D19. Keep the same test selection and verdict checks.

Compare D19 balanced cuts plus exact placement to two hybrid controls.
The primary control uses the same balanced cuts. A second control lets
hybrid assign each more-itertools item independently, retaining original
order inside each worker. Leave the other four suites unchanged.
Record paired ratios and ranges. Require at least 5% lower median paired
wall time and at least four wins against both controls before recommending
exact placement here. This is a local repeat on known workloads.
