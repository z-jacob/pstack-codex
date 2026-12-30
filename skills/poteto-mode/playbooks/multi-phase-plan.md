# Multi-phase plan

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Inspect existing behavior and constraints read-only. Scale the plan to the task, including one-file changes. For a boundary change compare two shapes with [architect](../../architect/SKILL.md).
2. Name the deliverable, dependencies, shared state, disjoint work, owners, target files, risk and stop points. Distinguish a product decision from a question a later experiment could answer.
3. For each unit give a checkbox, the observable result, a concrete verification method, and applicable regression or performance criteria. Label suggested PRs as proposals. Include a rollback approach for risky changes.
4. Present the plan in chat unless the user requested a file. List pending decisions and the next approvable step.

Stop after the plan. Do not implement, prototype, delegate implementation, commit, or open a PR. A later go covers only the agreed next unit when confirmation is staged.
