# Orchestrate

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Confirm scope, authorized delegation, independent reviewers and budget. Freeze one plan using [the checker](../tools/check_plan.py). Use exclusive file scopes or worktrees. Fail closed on missing isolation or review capacity.
2. Use [the coordinator](../tools/orchestrate.py) as a local ledger. Run python -B with the script path, a private persistent database path outside all checkouts, then init --plan PLAN --slots N. The default is one. Use status before resuming. Compare the saved plan, working tree, current revision, approvals and actual worker status.
3. Record approve TASK --actor USER --evidence REF only after explicit approval. Run start TASK --actor OWNER --timeout SECONDS. Pass the resulting attempt id and scope to the actual worker. The helper never dispatches agents. Do not place secrets in evidence.
4. Record submit or fail with TASK --actor OWNER --token ATTEMPT --evidence REF including the exact head and check results. A different verifier inspects the actual diff and reruns checks on that same head before accept or reject with the same flags and their own identity. Labels are operator supplied. Replan if an accepted revision changes.
5. On pause stop dispatch, coordinate actual worker shutdown and record pause. Use resume only within scope. For a timed out attempt verify the owner stopped, then recover with actor and evidence. Use retry with reason for failed work, up to three attempts total. Never infer publication or merge permission from acceptance.
