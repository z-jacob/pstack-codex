# Delegation and model selection

The parent owns the plan, current approval boundary and final verification. Only dispatch work if the active instructions and user scope allow delegation and a delegation tool is available. A reference to a worker role alone grants no permission. A request for a plan or review does not authorize implementation by a child.

## Choose the execution path

1. Prefer a single session for coupled work. For authorized parallel slices use [swarm](../../swarm/SKILL.md). For equivalent candidates and a shared rubric use [arena](../../arena/SKILL.md).
2. Inspect actual tool capabilities, capacity and registered roles. Select `poteto-agent` for an assigned engineering slice and `comment-sicko` for a comment review. If a named role is unavailable but generic delegation is available, include the corresponding [engineering brief](poteto-agent.md) or [comment brief](comment-sicko.md) and [worker rules](../worker.md) in the handoff. Report that fallback. A template cannot create a separate agent.
3. With no authorized delegation, process independent slices sequentially. Mark missing coverage. A single session cannot satisfy required independence, a blind comparison, or a model race. Leave such verdicts pending.
4. Use the host's inherited settings by default. Only for an explicit model or reasoning request, consult the available model list and tool schema. A different role name does not imply a different model. If a requested choice is unavailable, report the gap. If the choice is essential, leave that part blocked. Otherwise use the inherited configuration and disclose the substitution. Never retry an unsupported identifier, invent provider names, or edit global configuration.

## Dispatch and reconcile

Use [role preferences](preferences.md) to compare requested models against the actual available list. Count the parent's occupied slot separately. Cap the dispatch by remaining slots and the approved limit. In a blind review, give the judge anonymized artifacts and the fixed rubric. Record observed worker identity, role, actual model if exposed, assigned scope and outcome. Report a generic agent using a brief as a fallback, never as native role selection.

Give each worker an absolute path to the active `poteto-mode/SKILL.md` and `worker.md`, a task ID, expected result, baseline revision or input, allowed files, protected paths, approval limits and one check. Use fresh tasks for independent slices. Reuse a worker only for state it uniquely owns. A fork sharing a checkout is not an isolated workspace. Use separate output directories or serialize writes.

Track actual IDs and terminal states. On cancellation propagate the stop and identify any unresolved operations. Do not start a replacement writer until the old one has stopped. Check for scope overlap, inspect the diffs, rerun critical checks and identify any dropped or contradictory result. An unconfirmed worker is pending. Cite a reviewer or model only if verified.
