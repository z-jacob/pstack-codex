# Autopilot stack

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Draw dependencies. Base independent changes on trunk and dependent changes on their actual prerequisite. Name each owner and limit edits to its slice.
2. Implement and verify in dependency order. Work concurrently only on authorized disjoint slices. Open PRs only when requested through [opening a PR](opening-a-pr.md).
3. Track parent and head for every item. When a parent changes, inspect descendants, recompute the integration result, and rerun affected checks. A matching patch alone cannot establish compatibility with a different base.
4. Reconcile review feedback with [babysit](babysit.md) within scope. Require independent verification and current CI for a ready verdict. Preserve incomplete work and flag missing evidence.

Stop at handoff. Never merge or enable auto-merge in this flow. Return the dependency graph, links, head-specific verdicts and blockers.
