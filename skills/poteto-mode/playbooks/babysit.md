# Babysit

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Select one mode before acting. `check` is one read-only pass. `threads-only` handles review feedback within scope. `drive` works toward merge readiness under the user's limits. Default to check for a status question.
2. From the target checkout use Node.js 24.15+ and the absolute path to [watch-pr.ts](../tools/watch-pr.ts). Run `node <watcher> --pr <number> --status-only --pretty` for a one-shot GitHub report. Inspect unresolved threads. Exit 0 in status mode means the query succeeded. Only poll on request, with a bounded `--timeout <seconds>`. Use a configured connector if the CLI is unavailable. Report missing data as unknown.
3. Check conflicts first. If blocked by a stale base or conflict, report the branch and affected callers. Do not rebase, retarget or force-push in this flow. In check mode report findings without mutation.
4. Review unresolved threads using [review triage](../references/review-triage.md). Verify claims against the exact revision. In threads-only mode stop after the scoped work. A requested fix does not itself authorize sending replies or resolving threads.
5. For drive mode inspect failing checks, distinguish pre-existing failures and flakes, and verify fixes on the new head. Retry a confirmed flake at most once when authorized. Bound waiting by [autonomous run](autonomous-run.md). Treat missing approval as pending.

Return mode, base and head, conflicts, open threads, check status and the next blocker. Never merge in this flow.
