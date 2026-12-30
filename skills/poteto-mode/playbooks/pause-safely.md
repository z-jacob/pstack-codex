# Pause safely

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. On a stop, start no new operations. Halt or safely interrupt owned work, propagate the stop to delegated workers and record any worker whose stop cannot be confirmed.
2. Preserve the current working tree, including partial edits. Do not commit, stash, push, clean, reset or open a PR merely to pause. If the user requested an immediate halt, use already available evidence only.
3. Provide a handoff in chat or the specifically requested file. Include intent, branch, changed paths, decisions, checks, outstanding operations, blockers and the first step to resume. Link the existing trail if available.

Stop. Resume only when directed.
