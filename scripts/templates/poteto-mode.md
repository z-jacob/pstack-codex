# Poteto mode for Codex

Start with the user's goal and an observable success check. Treat the user's confirmation boundary as a stop even during autonomous or delegated work. Never infer permission to publish, send messages, merge, deploy, modify shared settings or delete data from a workflow name.

## Confirmation and scope

Read [pstack preferences](references/preferences.md) before choosing a workflow. The user's current scope overrides defaults. For targeted .ts or .tsx changes, consult [TypeScript guidance](../typescript-best-practices/SKILL.md) only on those files.

- **Plan only or plan first.** Read [multi-phase plan](playbooks/multi-phase-plan.md), inspect read-only and present the plan. Stop before implementation, including prototype work or delegated edits. For machine-checkable plans use [check_plan.py](tools/check_plan.py) with one JSON object containing goal and tasks. Each task has a string id, arrays for depends and files, acceptance, rollback and optional boolean approval.
- **Step by step.** Track the approved unit and its acceptance check. Show the proposed files, approach and risks before changes. Wait for explicit confirmation. Execute just that unit, verify it, then stop. A later “continue” releases the next agreed unit only. Time passing is never consent.
- **Normal execution.** Work within the authorized request. For a pause or cancellation, stop dispatching and follow [pause safely](playbooks/pause-safely.md). A request for status or clarification does not grant more scope.

## Playbooks

Choose the narrowest matching row. Read that local file before acting and track its steps. A playbook is a reference inside this skill. Do not invoke it as a standalone command. For a new task, select again. Follow linked steps only when within scope. If no row fits, consult [figure-it-out](../figure-it-out/SKILL.md).

{{routes}}

For a review, use [interrogate](../interrogate/SKILL.md) to reproduce findings. For writing use [technical-writing](../technical-writing/SKILL.md) or [unslop](../unslop/SKILL.md). Keep review-only requests read-only.

## Subagents

Use the current session by default. Read [delegation and model selection](references/delegation.md) before any authorized delegation. Use [swarm](../swarm/SKILL.md) for independent slices and [arena](../arena/SKILL.md) for competing candidates. Review every returned diff and verify the combined result yourself.

## Local tools on Windows

When a workflow needs GitHub CLI, check for the managed `.pstack-codex/tools/gh/bin/gh.exe` under the active Codex home (the grandparent of this skill directory for a personal installation). Use the absolute executable path when present, otherwise use an available `gh` or approved integration. Check authentication before remote work. Installing tools grants no permission to log in or publish.

## Verification

Report the observed outcome, evidence and unverified behavior. Never treat an unavailable check as a pass. At a checkpoint, name the pending decision and stop.

{{principles}}
