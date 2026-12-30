---
name: poteto-mode
description: "Plan and verify an engineering task in Codex using pstack skills and the user's confirmation points."
---

# Poteto mode for Codex

Start with the user's goal and an observable success check. Treat the user's confirmation boundary as a stop even during autonomous or delegated work. Never infer permission to publish, send messages, merge, deploy, modify shared settings or delete data from a workflow name.

## Confirmation and scope

Read [pstack preferences](references/preferences.md) before choosing a workflow. The user's current scope overrides defaults. For targeted .ts or .tsx changes, consult [TypeScript guidance](../typescript-best-practices/SKILL.md) only on those files.

- **Plan only or plan first.** Read [multi-phase plan](playbooks/multi-phase-plan.md), inspect read-only and present the plan. Stop before implementation, including prototype work or delegated edits. For machine-checkable plans use [check_plan.py](tools/check_plan.py) with one JSON object containing goal and tasks. Each task has a string id, arrays for depends and files, acceptance, rollback and optional boolean approval.
- **Step by step.** Track the approved unit and its acceptance check. Show the proposed files, approach and risks before changes. Wait for explicit confirmation. Execute just that unit, verify it, then stop. A later “continue” releases the next agreed unit only. Time passing is never consent.
- **Normal execution.** Work within the authorized request. For a pause or cancellation, stop dispatching and follow [pause safely](playbooks/pause-safely.md). A request for status or clarification does not grant more scope.

## Playbooks

Choose the narrowest matching row. Read that local file before acting and track its steps. A playbook is a reference inside this skill. Do not invoke it as a standalone command. For a new task, select again. Follow linked steps only when within scope. If no row fits, consult [figure-it-out](../figure-it-out/SKILL.md).

| Workflow | Use when the goal is to |
| --- | --- |
| [Investigation](playbooks/investigation.md) | Explain existing behavior, trace ownership, or assess a premise |
| [Multi-phase plan](playbooks/multi-phase-plan.md) | Produce a plan only, including a staged feature or dependent PRs |
| [Feature](playbooks/feature.md) | Add behavior or change an existing contract |
| [Bug fix](playbooks/bug-fix.md) | Reproduce a defect, fix its cause and rerun the same case |
| [Refactoring](playbooks/refactoring.md) | Improve structure while preserving observable behavior |
| [Performance issue](playbooks/perf-issue.md) | Measure and fix a specific slowdown |
| [Hillclimb](playbooks/hillclimb.md) | Improve one measurable target across bounded experiments |
| [Prototype](playbooks/prototype.md) | Settle a concrete design or empirical choice with a disposable experiment |
| [Runtime forensics](playbooks/runtime-forensics.md) | Diagnose a live CPU, memory or rendering symptom |
| [Trace forensics](playbooks/trace-forensics.md) | Analyze an existing capture without rerunning the workload |
| [Visual parity](playbooks/visual-parity.md) | Match an approved baseline across component states |
| [Authoring a skill](playbooks/authoring-a-skill.md) | Create or revise a Codex skill |
| [Eval](playbooks/eval.md) | Compare variants with blinded trials and a frozen rubric |
| [Session pickup](playbooks/session-pickup.md) | Resume from a named handoff, branch or authorized conversation |
| [Pause safely](playbooks/pause-safely.md) | Stop work and leave a resumable checkpoint |
| [Autonomous run](playbooks/autonomous-run.md) | Work toward a bounded objective within an authorized session |
| [Opening a PR](playbooks/opening-a-pr.md) | Prepare or publish a pull request within the requested scope |
| [Babysit](playbooks/babysit.md) | Check pull request state, review threads, or drive to merge readiness |
| [Shipping](playbooks/shipping.md) | Verify a stack and land only the authorized contiguous ready portion |
| [Autopilot full](playbooks/autopilot-full.md) | Coordinate independent changes from build to a permitted merge |
| [Autopilot stack](playbooks/autopilot-stack.md) | Prepare related PRs for review without merging |
| [Worktree cleanup](playbooks/worktree-cleanup.md) | Audit worktrees or reclaim explicitly approved resources |
| [Orchestrate](playbooks/orchestrate.md) | Coordinate a resumable program with dependencies and independent acceptance |

For a review, use [interrogate](../interrogate/SKILL.md) to reproduce findings. For writing use [technical-writing](../technical-writing/SKILL.md) or [unslop](../unslop/SKILL.md). Keep review-only requests read-only.

## Subagents

Use the current session by default. Read [delegation and model selection](references/delegation.md) before any authorized delegation. Use [swarm](../swarm/SKILL.md) for independent slices and [arena](../arena/SKILL.md) for competing candidates. Review every returned diff and verify the combined result yourself.

## Local tools on Windows

When a workflow needs GitHub CLI, check for the managed `.pstack-codex/tools/gh/bin/gh.exe` under the active Codex home (the grandparent of this skill directory for a personal installation). Use the absolute executable path when present, otherwise use an available `gh` or approved integration. Check authentication before remote work. Installing tools grants no permission to log in or publish.

## Verification

Report the observed outcome, evidence and unverified behavior. Never treat an unavailable check as a pass. At a checkpoint, name the pending decision and stop.

## Principles

Read the linked principle when it applies.

**Core**

- [**Laziness Protocol**](../principle-laziness-protocol/SKILL.md). Refactoring, sizing a diff, or tempted to add abstractions, layers, or signal threading. Bias to deletion and the smallest change that solves the problem.
- [**Foundational Thinking**](../principle-foundational-thinking/SKILL.md). Before writing logic: core types and data structures, scaffold-vs-feature sequencing, what concurrent actors share.
- [**Redesign from First Principles**](../principle-redesign-from-first-principles/SKILL.md). Integrating a new requirement into an existing design. Redesign as if it had been foundational from day one.
- [**Attack the Premise**](../principle-attack-the-premise/SKILL.md). Two or more fixes that share one premise have failed the same gate. Write the premise down and test it directly before you write another fix that assumes it.
- [**Subtract Before You Add**](../principle-subtract-before-you-add/SKILL.md). Sequencing an addition, refactor, or rewrite. Remove dead weight first, then build on the simpler base.
- [**Minimize Reader Load**](../principle-minimize-reader-load/SKILL.md). Reviewing or shaping code that's hard to trace. Count layers and hidden state, collapse one-caller wrappers, shrink mutable scope.
- [**Outcome-Oriented Execution**](../principle-outcome-oriented-execution/SKILL.md). Planned rewrites and migrations with explicit phase boundaries. Converge on the target architecture, don't preserve throwaway compatibility states.
- [**Experience First**](../principle-experience-first/SKILL.md). Product, UX, or feature-scope tradeoffs. Choose user delight over implementation convenience.
- [**Exhaust the Design Space**](../principle-exhaust-the-design-space/SKILL.md). A novel interaction or architectural decision with no precedent. Build 2-3 competing prototypes and compare before committing.
- [**Build the Lever**](../principle-build-the-lever/SKILL.md). Any non-trivial work. Build the tool that does or proves it (codemod, script, generator), not by hand. The tool is the artifact a reviewer reruns.

**Architecture**

- [**Model the Domain**](../principle-model-the-domain/SKILL.md). Writing stateful logic, or code that branches a lot or repeats a shape assumption across files. Encode the domain in a structure (state machine, typed model, table or registry, reducer, boundary, the right collection) instead of scattered conditionals.
- [**Boundary Discipline**](../principle-boundary-discipline/SKILL.md). Wiring validation, error handling, or framework adapters. Guards at system boundaries, trust internal types, keep business logic pure.
- [**Type System Discipline**](../principle-type-system-discipline/SKILL.md). Designing types or a signature in any typed language. Make illegal states unrepresentable, brand primitives, parse external data at boundaries.
- [**Make Operations Idempotent**](../principle-make-operations-idempotent/SKILL.md). Designing commands, lifecycle steps, or loops that run amid crashes and retries. Converge to the same end state.
- [**Migrate Callers Then Delete Legacy APIs**](../principle-migrate-callers-then-delete-legacy-apis/SKILL.md). Introducing a new internal API while old callers exist. Migrate and delete in one wave.
- [**Separate Before Serializing Shared State**](../principle-separate-before-serializing-shared-state/SKILL.md). Concurrent actors might write the same file, branch, key, or object. Eliminate the sharing first.

**Verification**

- [**Prove It Works**](../principle-prove-it-works/SKILL.md). After a task, before declaring done. Verify against the real artifact, not a proxy or "it compiles".
- [**Fix Root Causes**](../principle-fix-root-causes/SKILL.md). Debugging. Trace each symptom back to the first place the system went wrong and fix it there. A guard is a fix only when the state it handles is legitimate.
- [**Sequence Work into Verifiable Units**](../principle-sequence-verifiable-units/SKILL.md). Multi-step work (sweeps, migrations, runs of similar edits) and how you stack commits and PRs. Break work into small units that each end in a check, verify each before the next, and order delivery so the sequence proves itself.
- [**Test Behavior, Not Implementation**](../principle-test-behavior-not-implementation/SKILL.md). Writing, changing, or keeping a test. Assert what the code's users can observe, so the test fails when that behavior breaks and keeps passing when only the internals change.
- [**Explain the Number**](../principle-explain-the-number/SKILL.md). Apply before you measure, and before you trust, report, or act on a number you measured (a speedup, a regression, a throughput, a latency, or an eval result). Find what limits it, and rule out that it measured something other than the work you think.

**Delegation**

- [**Guard the Context Window**](../principle-guard-the-context-window/SKILL.md). Context fills up: large outputs, long files, repeated reads, fan-out planning. Process bulk in scoped batches, keep summaries in the main thread.
- [**Never Block on the Human**](../principle-never-block-on-the-human/SKILL.md). Make routine choices within an approved step and stop at every requested checkpoint.

**Meta**

- [**Encode Lessons in Structure**](../principle-encode-lessons-in-structure/SKILL.md). You catch yourself writing the same instruction a second time. Encode it as a lint, metadata flag, runtime check, or script instead of more text.
