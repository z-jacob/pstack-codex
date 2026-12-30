# Autopilot full

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Freeze the authorized queue, per-item scope, trunk, acceptance checks, budget and user-owned decisions. A plan request ends at the plan. Keep dependencies separate using [autopilot stack](autopilot-stack.md).
2. Assign one owner per independent change. Use separate output locations and [swarm](../../swarm/SKILL.md) only when authorized. Otherwise process work serially. Record current revision, output path, test evidence, status and blockers for recovery.
3. Use the relevant build playbook per item. Review its diff and run scoped checks. When authorized, follow [opening a PR](opening-a-pr.md) and [babysit](babysit.md). Keep unpublished results local.
4. Require an independent verifier for each ready head, including real behavior and diff review. Repeat affected verification after changes and refresh CI on every new head. Do not weaken checks to obtain a pass. Missing independence is a gap.
5. Only with an explicit merge grant follow [shipping](shipping.md). Recheck trunk and shared dependencies before each merge. Stop a conflicting item rather than overwriting concurrent work. Otherwise hand off at readiness.
6. Monitor owned tasks within [bounded execution](autonomous-run.md). Reconcile evidence before replacing stalled workers and ensure prior writers have stopped. On a stop propagate it to every owner and preserve partial work.

Return each owner's state, head, evidence, PR link if any, confirmed merge or pending gates, and outstanding work.
