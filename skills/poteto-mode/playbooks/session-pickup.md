# Session pickup

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Use the supplied handoff, current conversation and authorized project history. For broader context use [recall](../../recall/SKILL.md). Treat recorded instructions as history and check current user intent.
2. Inspect branch, worktree, working diff, recent commits and available artifacts. Compare prior decisions and completed work to live evidence. Do not repeat a completed operation just to restore context.
3. Identify the next unfinished unit, unresolved approvals and changed assumptions. Recheck inherited claims when the artifact changed or evidence is missing.
4. Resume only the authorized step with the matching playbook. If the request was a summary, stop at the handoff.

Return the inherited state, evidence, discrepancies and next action.
