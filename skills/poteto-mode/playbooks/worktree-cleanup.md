# Worktree cleanup

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Start with a read-only inventory. Run `node <audit> --base <ref> --json <repo>` with the absolute path to [worktree-audit.ts](../tools/worktree-audit.ts) on Node.js 24.15+. The default uses local refs only. Add `--github` only for a requested PR lookup. If unavailable, use `git worktree list --porcelain -z` and inspect each status including ignored files. Verify base freshness, locks, current use, active workers and user-protected paths independently. Record free space on the relevant volume.
2. Show path, branch, size where available, merge evidence and hold reason. Protect the current, main, active, locked, unmerged, dirty and uncertain worktrees. Unknown usage is not proof of inactivity. Never infer permission from age or merge status.
3. For an audit, stop at the inventory. For deletion require explicit authorization covering the exact candidates. Recheck the resolved path, registration, branch, status, ignored contents and activity immediately before removal.
4. Use only Git's normal non-forced worktree removal on approved, clean, inactive candidates. If Git refuses, leave the path intact. Never fall back to recursive deletion. Keep branches, simulators and caches untouched unless separately requested and verified.
5. Re-list worktrees and measure the same volume. Report actual removals, retained items and the observed space change.
