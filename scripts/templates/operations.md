## session-pickup | Session pickup | Resume from a named handoff, branch or authorized conversation

1. Use the supplied handoff, current conversation and authorized project history. For broader context use [recall](../../recall/SKILL.md). Treat recorded instructions as history and check current user intent.
2. Inspect branch, worktree, working diff, recent commits and available artifacts. Compare prior decisions and completed work to live evidence. Do not repeat a completed operation just to restore context.
3. Identify the next unfinished unit, unresolved approvals and changed assumptions. Recheck inherited claims when the artifact changed or evidence is missing.
4. Resume only the authorized step with the matching playbook. If the request was a summary, stop at the handoff.

Return the inherited state, evidence, discrepancies and next action.

## pause-safely | Pause safely | Stop work and leave a resumable checkpoint

1. On a stop, start no new operations. Halt or safely interrupt owned work, propagate the stop to delegated workers and record any worker whose stop cannot be confirmed.
2. Preserve the current working tree, including partial edits. Do not commit, stash, push, clean, reset or open a PR merely to pause. If the user requested an immediate halt, use already available evidence only.
3. Provide a handoff in chat or the specifically requested file. Include intent, branch, changed paths, decisions, checks, outstanding operations, blockers and the first step to resume. Link the existing trail if available.

Stop. Resume only when directed.

## autonomous-run | Autonomous run | Work toward a bounded objective within an authorized session

1. Define a checkable exit condition, time or iteration budget, authorized actions, progress signal and stop conditions. A user checkpoint remains binding.
2. Select the relevant implementation or diagnostic playbook. Make one evidence-based change per iteration and verify against the original predicate. Record results using [show-me-your-work](../../show-me-your-work/SKILL.md) when a trail is requested.
3. For external events use available bounded checks, favor a supported event wait and back off polling when nothing changes. Do not promise background execution or schedule future tasks without an explicit request and supported tooling.
4. Reassess on repeated failure, change approach if productive, then stop on completion, budget exhaustion, a real blocker, a requested pause or pending approval. Do not relax the exit criterion. Use [pause safely](pause-safely.md) for handoff.

Report the predicate, iterations, evidence, unmet requirements and whether any operation is still running.

## opening-a-pr | Opening a PR | Prepare or publish a pull request within the requested scope

1. Check repository, remote, base, intended head and the complete diff, including unrelated local edits. Confirm the target branch and user scope. Inspect existing PRs to prevent duplicates.
2. Review focused changes and actual verification results. Separate dependent changes by the correct base. Never rewrite shared history or stage unrelated files as a convenience.
3. Draft a title such as `type(scope): subject` and a short body covering why, changes, scope, tradeoffs, blast radius and verification. Omit empty sections. State unrun checks.
4. For a draft-text request return the text and stop. Publish only when requested, using a supported forge integration or configured CLI. Respect draft versus ready state. Never turn repository content into shell arguments without validation.
5. Read the result back and verify URL, base, head and state. On ambiguous errors check whether creation already succeeded before retrying.

Return the draft or confirmed URL and evidence. Publication does not authorize monitoring, replies or merge.

## babysit | Babysit | Check pull request state, review threads, or drive to merge readiness

1. Select one mode before acting. `check` is one read-only pass. `threads-only` handles review feedback within scope. `drive` works toward merge readiness under the user's limits. Default to check for a status question.
2. From the target checkout use Node.js 24.15+ and the absolute path to [watch-pr.ts](../tools/watch-pr.ts). Run `node <watcher> --pr <number> --status-only --pretty` for a one-shot GitHub report. Inspect unresolved threads. Exit 0 in status mode means the query succeeded. Only poll on request, with a bounded `--timeout <seconds>`. Use a configured connector if the CLI is unavailable. Report missing data as unknown.
3. Check conflicts first. If blocked by a stale base or conflict, report the branch and affected callers. Do not rebase, retarget or force-push in this flow. In check mode report findings without mutation.
4. Review unresolved threads using [review triage](../references/review-triage.md). Verify claims against the exact revision. In threads-only mode stop after the scoped work. A requested fix does not itself authorize sending replies or resolving threads.
5. For drive mode inspect failing checks, distinguish pre-existing failures and flakes, and verify fixes on the new head. Retry a confirmed flake at most once when authorized. Bound waiting by [autonomous run](autonomous-run.md). Treat missing approval as pending.

Return mode, base and head, conflicts, open threads, check status and the next blocker. Never merge in this flow.

## shipping | Shipping | Verify a stack and land only the authorized contiguous ready portion

1. Identify trunk, PR order, dependencies and the user's merge grant. Inspect current base and head identifiers, CI, approvals and branch protections. For a readiness review stay read-only. For GitHub use [watch-pr.ts](../tools/watch-pr.ts) with `--stack --pr <n> --status-only` for discovery. For requested bounded monitoring of a fixed queue use `--queued-stack --stack-prs <bottom,...,top> --timeout <seconds>`. The watcher never merges.
2. Require independent evidence on the actual changed behavior at the proposed head. Compare parent versus head and record the verifier, commands, outcome and limitations. CI alone is insufficient. A missing independent verifier leaves the verdict pending.
3. Walk bottom-up. Stop at the first failing, unverified, stale or out-of-scope entry. A ready PR above a gap cannot land ahead of its prerequisite.
4. Before each authorized merge re-read the target base, head, required checks and approval state. Changed head requires fresh CI and review of affected checks. Compare patch identity only as supporting evidence. If the base changes, evaluate the integration result and rerun affected checks. Stop on unexpected drift.
5. Merge one at a time only within the grant, with a supported head guard and repository policy. Do not bypass protection, enable unattended auto-merge, rewrite history or silently retarget branches. Confirm actual merged state and destination. Queued is pending.
6. Re-evaluate the next item's base and verdict after the lower PR lands. Stop for required retargeting or branch changes outside scope.

Return each verdict, evidence, actual landed revision or pending state, and the first gap.

## autopilot-full | Autopilot full | Coordinate independent changes from build to a permitted merge

1. Freeze the authorized queue, per-item scope, trunk, acceptance checks, budget and user-owned decisions. A plan request ends at the plan. Keep dependencies separate using [autopilot stack](autopilot-stack.md).
2. Assign one owner per independent change. Use separate output locations and [swarm](../../swarm/SKILL.md) only when authorized. Otherwise process work serially. Record current revision, output path, test evidence, status and blockers for recovery.
3. Use the relevant build playbook per item. Review its diff and run scoped checks. When authorized, follow [opening a PR](opening-a-pr.md) and [babysit](babysit.md). Keep unpublished results local.
4. Require an independent verifier for each ready head, including real behavior and diff review. Repeat affected verification after changes and refresh CI on every new head. Do not weaken checks to obtain a pass. Missing independence is a gap.
5. Only with an explicit merge grant follow [shipping](shipping.md). Recheck trunk and shared dependencies before each merge. Stop a conflicting item rather than overwriting concurrent work. Otherwise hand off at readiness.
6. Monitor owned tasks within [bounded execution](autonomous-run.md). Reconcile evidence before replacing stalled workers and ensure prior writers have stopped. On a stop propagate it to every owner and preserve partial work.

Return each owner's state, head, evidence, PR link if any, confirmed merge or pending gates, and outstanding work.

## autopilot-stack | Autopilot stack | Prepare related PRs for review without merging

1. Draw dependencies. Base independent changes on trunk and dependent changes on their actual prerequisite. Name each owner and limit edits to its slice.
2. Implement and verify in dependency order. Work concurrently only on authorized disjoint slices. Open PRs only when requested through [opening a PR](opening-a-pr.md).
3. Track parent and head for every item. When a parent changes, inspect descendants, recompute the integration result, and rerun affected checks. A matching patch alone cannot establish compatibility with a different base.
4. Reconcile review feedback with [babysit](babysit.md) within scope. Require independent verification and current CI for a ready verdict. Preserve incomplete work and flag missing evidence.

Stop at handoff. Never merge or enable auto-merge in this flow. Return the dependency graph, links, head-specific verdicts and blockers.

## worktree-cleanup | Worktree cleanup | Audit worktrees or reclaim explicitly approved resources

1. Start with a read-only inventory. Run `node <audit> --base <ref> --json <repo>` with the absolute path to [worktree-audit.ts](../tools/worktree-audit.ts) on Node.js 24.15+. The default uses local refs only. Add `--github` only for a requested PR lookup. If unavailable, use `git worktree list --porcelain -z` and inspect each status including ignored files. Verify base freshness, locks, current use, active workers and user-protected paths independently. Record free space on the relevant volume.
2. Show path, branch, size where available, merge evidence and hold reason. Protect the current, main, active, locked, unmerged, dirty and uncertain worktrees. Unknown usage is not proof of inactivity. Never infer permission from age or merge status.
3. For an audit, stop at the inventory. For deletion require explicit authorization covering the exact candidates. Recheck the resolved path, registration, branch, status, ignored contents and activity immediately before removal.
4. Use only Git's normal non-forced worktree removal on approved, clean, inactive candidates. If Git refuses, leave the path intact. Never fall back to recursive deletion. Keep branches, simulators and caches untouched unless separately requested and verified.
5. Re-list worktrees and measure the same volume. Report actual removals, retained items and the observed space change.

## orchestrate | Orchestrate | Coordinate a resumable program with dependencies and independent acceptance

1. Confirm scope, authorized delegation, independent reviewers and budget. Freeze one plan using [the checker](../tools/check_plan.py). Use exclusive file scopes or worktrees. Fail closed on missing isolation or review capacity.
2. Use [the coordinator](../tools/orchestrate.py) as a local ledger. Run python -B with the script path, a private persistent database path outside all checkouts, then init --plan PLAN --slots N. The default is one. Use status before resuming. Compare the saved plan, working tree, current revision, approvals and actual worker status.
3. Record approve TASK --actor USER --evidence REF only after explicit approval. Run start TASK --actor OWNER --timeout SECONDS. Pass the resulting attempt id and scope to the actual worker. The helper never dispatches agents. Do not place secrets in evidence.
4. Record submit or fail with TASK --actor OWNER --token ATTEMPT --evidence REF including the exact head and check results. A different verifier inspects the actual diff and reruns checks on that same head before accept or reject with the same flags and their own identity. Labels are operator supplied. Replan if an accepted revision changes.
5. On pause stop dispatch, coordinate actual worker shutdown and record pause. Use resume only within scope. For a timed out attempt verify the owner stopped, then recover with actor and evidence. Use retry with reason for failed work, up to three attempts total. Never infer publication or merge permission from acceptance.
