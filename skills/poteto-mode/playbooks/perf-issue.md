# Performance issue

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Pin the workload, machine state, revision, sample count and user-visible metric. Capture a baseline trace and validate it with [benchmark-checklist](../../benchmark-checklist/SKILL.md). Separate errors from successful work.
2. Locate the limiting path. Consider eliminating unused work, caching, doing less, deferring, moving off the critical path, parallelizing independent work, then optimizing the remaining cost. Test the cheapest plausible mechanism first.
3. Plan the change and respect confirmation before editing. Change one thing, run correctness checks and capture a comparable trace. Compare distributions and end-to-end effects, including regressions outside the hot path.
4. If the effect is inside the noise or the workload changed, call it inconclusive. For repeated optimization toward a target use [hillclimb](hillclimb.md).

Report baseline, final value, units, sample spread, delta, artifact locations and functional checks.
