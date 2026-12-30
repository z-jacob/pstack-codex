# Autonomous run

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Define a checkable exit condition, time or iteration budget, authorized actions, progress signal and stop conditions. A user checkpoint remains binding.
2. Select the relevant implementation or diagnostic playbook. Make one evidence-based change per iteration and verify against the original predicate. Record results using [show-me-your-work](../../show-me-your-work/SKILL.md) when a trail is requested.
3. For external events use available bounded checks, favor a supported event wait and back off polling when nothing changes. Do not promise background execution or schedule future tasks without an explicit request and supported tooling.
4. Reassess on repeated failure, change approach if productive, then stop on completion, budget exhaustion, a real blocker, a requested pause or pending approval. Do not relax the exit criterion. Use [pause safely](pause-safely.md) for handoff.

Report the predicate, iterations, evidence, unmet requirements and whether any operation is still running.
