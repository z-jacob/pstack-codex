# Hillclimb

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Establish a realistic reproducer and one metric with direction, target, attempt budget, minimum evidence and regression gates. Confirm ambiguous goals. Choose a stopping rule before running.
2. Prove the harness distinguishes easy and hard cases. Freeze the command, sample strategy, workload and error accounting with [benchmark-checklist](../../benchmark-checklist/SKILL.md). Record baseline and passing gates.
3. Keep a [decision trail](../../show-me-your-work/SKILL.md). Record each hypothesis, change, before and after samples, delta, test result and disposition. For speed use the order in [performance issue](perf-issue.md).
4. Try one mechanism per iteration on the last accepted state. Isolate parallel trials when permitted and retest the combined result. Keep a change only beyond noise with passing checks. Undo only the unsuccessful experiment's own edits.
5. On a plateau revisit assumptions and switch hypotheses. Stop at the target with sufficient evidence, the agreed limit, a user checkpoint or a documented blocker. Never lower the target to claim success.

Report baseline to final, work and errors, attempts kept and discarded, evidence, and the best remaining hypothesis.
