# Shipping

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Identify trunk, PR order, dependencies and the user's merge grant. Inspect current base and head identifiers, CI, approvals and branch protections. For a readiness review stay read-only. For GitHub use [watch-pr.ts](../tools/watch-pr.ts) with `--stack --pr <n> --status-only` for discovery. For requested bounded monitoring of a fixed queue use `--queued-stack --stack-prs <bottom,...,top> --timeout <seconds>`. The watcher never merges.
2. Require independent evidence on the actual changed behavior at the proposed head. Compare parent versus head and record the verifier, commands, outcome and limitations. CI alone is insufficient. A missing independent verifier leaves the verdict pending.
3. Walk bottom-up. Stop at the first failing, unverified, stale or out-of-scope entry. A ready PR above a gap cannot land ahead of its prerequisite.
4. Before each authorized merge re-read the target base, head, required checks and approval state. Changed head requires fresh CI and review of affected checks. Compare patch identity only as supporting evidence. If the base changes, evaluate the integration result and rerun affected checks. Stop on unexpected drift.
5. Merge one at a time only within the grant, with a supported head guard and repository policy. Do not bypass protection, enable unattended auto-merge, rewrite history or silently retarget branches. Confirm actual merged state and destination. Queued is pending.
6. Re-evaluate the next item's base and verdict after the lower PR lands. Stop for required retargeting or branch changes outside scope.

Return each verdict, evidence, actual landed revision or pending state, and the first gap.
