---
name: swarm
description: "Partition a task into slices, collect evidence and report coverage. Parallel execution requires authorized delegation."
---

# Swarm

Check the user's requested scope and available Codex tools first. Delegate only when authorized. Otherwise work sequentially, label self-review, and report any unmet independence or concurrency requirement. Follow [delegation and model selection](../poteto-mode/references/delegation.md) before dispatch.

## Start

Open a checklist with one entry per phase before launching anything.

1. Frame
2. Fan out
3. Aggregate
4. Report

## Phase A: Frame

1. State the done predicate and the artifact or report the swarm must return.
2. Choose the shape. Partition into slices, race N workers on identical briefs, or mix both. For a race or mixed shape, declare `first pass`, `rank all`, or `best-of` before spawning.
3. Use the current model. For a requested model race, verify the available models before promising coverage. A sequential pass cannot establish a race winner.
4. Give each worker its own writable output when it writes. When workers verify or measure commits, each brief names the exact SHAs. A measurement brief also names the method (sample count, what one sample is, order). The worker records both in its result.

## Phase B: Fan out

Dispatch independent slices using available Codex delegation tools when permitted. Keep outputs disjoint. For sequential work, record evidence per slice.

Specify the base commit in the brief. Verify the checkout before measuring it.

Every brief stands alone. Include the goal, scope, exact slice or race arm, how to verify, and what to report. Reports use `PASS`, `ISSUES`, or `BLOCKED` with evidence. A worker that can prove a defect reports `ISSUES` and lists every issue it can prove, not only the first.

On dropout, preserve completed results and mark the missing slice. Never claim coverage or a race winner without adequate evidence.

## Phase C: Aggregate

Read the terminal results. Drop a result that does not record the SHAs and method its brief names, and repeat that slice once if permitted. After a second miss, record a gap. A gap does not count as a pass. For coverage, every required slice needs a result. For a race, apply the selection rule declared up front. Use first pass, rank all, or best-of. Do not paste raw worker dumps.

## Phase D: Report

Return one consolidated in-chat report with a result table, issue one-liners, gaps or dropouts, and the race rule when used.
