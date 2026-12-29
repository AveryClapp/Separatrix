# D7 · exploratory live layout comparison

After D6, repeat the fixed 14-step, three-block sequences. Compare independent
slots, a joint layout and a layout fitted under independent changes. Use the
D6 training masks and median D6 cold task times with a hypothetical 1 ms fee
for layout choice only. No delays are injected. Include the planning call on
each cold start. No calibration collection or provisioning is timed. Shuffle
the three methods at each step with one seed-2030 generator. Require every
exit and stderr to match D6 and all stdout digests to agree. Report block
sums and ratios to singletons. This is a post hoc implementation check on
known workloads, with no additional claim of out-of-sample performance.
