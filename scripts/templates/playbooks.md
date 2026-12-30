## investigation | Investigation | Explain existing behavior, trace ownership, or assess a premise

1. Keep the investigation read-only. State the question and locate the entry point, data owners, callers and tests with [how](../../how/SKILL.md).
2. Trace one concrete example end to end. For design history, consult [why](../../why/SKILL.md) and distinguish author statements from inference.
3. Check the strongest counterexample. Document missing evidence and cite file paths, symbols or commits. For a decision compare options against the same criteria.

Return the observed behavior, caveats and a recommendation. A proposed fix needs its own scope.

## multi-phase-plan | Multi-phase plan | Produce a plan only, including a staged feature or dependent PRs

1. Inspect existing behavior and constraints read-only. Scale the plan to the task, including one-file changes. For a boundary change compare two shapes with [architect](../../architect/SKILL.md).
2. Name the deliverable, dependencies, shared state, disjoint work, owners, target files, risk and stop points. Distinguish a product decision from a question a later experiment could answer.
3. For each unit give a checkbox, the observable result, a concrete verification method, and applicable regression or performance criteria. Label suggested PRs as proposals. Include a rollback approach for risky changes.
4. Present the plan in chat unless the user requested a file. List pending decisions and the next approvable step.

Stop after the plan. Do not implement, prototype, delegate implementation, commit, or open a PR. A later go covers only the agreed next unit when confirmation is staged.

## feature | Feature | Add behavior or change an existing contract

1. Trace an example from the caller to the user-visible result. Capture today's behavior and the acceptance criteria. Name the contract, the owner of mutable state and the data shape using [model the domain](../../principle-model-the-domain/SKILL.md).
2. Compare two viable designs with [architect](../../architect/SKILL.md). Show the preferred shape, alternatives, files and checks. Identify blocking prerequisites, independent slices, shared writes and the smallest safe unit. Stop here when approval is required.
3. Implement the approved unit with one owner for coupled changes. When authorized, assign disjoint slices via [swarm](../../swarm/SKILL.md) or compare isolated alternatives via [arena](../../arena/SKILL.md). Do not use multiple writers for a shared target.
4. Inspect every affected caller, verify the real interaction and cover the prior behavior. Record any inconclusive surface. For disputed designs use [interrogate](../../interrogate/SKILL.md) to reproduce objections. Verify each unit before starting the next.

Report what changed, the chosen design, evidence and gaps. Follow [opening a PR](opening-a-pr.md) only for a requested publication.

## bug-fix | Bug fix | Reproduce a defect, fix its cause and rerun the same case

1. Capture a minimal input, expected behavior, observed failure, revision and environment. Exercise the affected surface. If blocked, narrow the trigger and name the missing prerequisite.
2. Trace the relevant code and regression history via [why](../../why/SKILL.md). List competing explanations, test the most discriminating split and eliminate hypotheses using observations. Separate a proven mechanism from a suspected one.
3. State the proposed repair and affected contracts. Use [architect](../../architect/SKILL.md) across boundaries. Wait at the agreed checkpoint. Use [tdd](../../tdd/SKILL.md) for a cheap local regression path and confirm the intended failure before fixing.
4. Apply the smallest supported change. Remove only your own temporary instrumentation. Re-run the original repro on the same surface, then nearby checks. A unit test cannot substitute for an unavailable real-world reproduction.

Report cause, before and after evidence, regression coverage and unverified behavior. Separate unrelated defects.

## refactoring | Refactoring | Improve structure while preserving observable behavior

1. Pin behavior with representative inputs, snapshots or a characterization harness before moving code. Preserve edge cases, error semantics and externally supported interfaces.
2. Name the missing structure and compare the module or type boundaries with [architect](../../architect/SKILL.md). Identify branches or invalid states the change removes. Separate feature requests and defects from this refactor.
3. After the relevant approval, remove dead paths in scope and migrate in small units. Keep the same checks green. For internal API changes inspect all consumers, string references, generated paths and docs before removing obsolete entry points.
4. Compare old and new results on the actual artifact, including failures. Review the diff for unintended behavior changes and explain the reduction in reader effort. Back out only your own unsupported edits.

Report the contract, equivalence evidence, remaining risks and any behavior changes that require a separate decision.

## perf-issue | Performance issue | Measure and fix a specific slowdown

1. Pin the workload, machine state, revision, sample count and user-visible metric. Capture a baseline trace and validate it with [benchmark-checklist](../../benchmark-checklist/SKILL.md). Separate errors from successful work.
2. Locate the limiting path. Consider eliminating unused work, caching, doing less, deferring, moving off the critical path, parallelizing independent work, then optimizing the remaining cost. Test the cheapest plausible mechanism first.
3. Plan the change and respect confirmation before editing. Change one thing, run correctness checks and capture a comparable trace. Compare distributions and end-to-end effects, including regressions outside the hot path.
4. If the effect is inside the noise or the workload changed, call it inconclusive. For repeated optimization toward a target use [hillclimb](hillclimb.md).

Report baseline, final value, units, sample spread, delta, artifact locations and functional checks.

## hillclimb | Hillclimb | Improve one measurable target across bounded experiments

1. Establish a realistic reproducer and one metric with direction, target, attempt budget, minimum evidence and regression gates. Confirm ambiguous goals. Choose a stopping rule before running.
2. Prove the harness distinguishes easy and hard cases. Freeze the command, sample strategy, workload and error accounting with [benchmark-checklist](../../benchmark-checklist/SKILL.md). Record baseline and passing gates.
3. Keep a [decision trail](../../show-me-your-work/SKILL.md). Record each hypothesis, change, before and after samples, delta, test result and disposition. For speed use the order in [performance issue](perf-issue.md).
4. Try one mechanism per iteration on the last accepted state. Isolate parallel trials when permitted and retest the combined result. Keep a change only beyond noise with passing checks. Undo only the unsuccessful experiment's own edits.
5. On a plateau revisit assumptions and switch hypotheses. Stop at the target with sufficient evidence, the agreed limit, a user checkpoint or a documented blocker. Never lower the target to claim success.

Report baseline to final, work and errors, attempts kept and discarded, evidence, and the best remaining hypothesis.

## prototype | Prototype | Settle a concrete design or empirical choice with a disposable experiment

1. Name the decision and what observation could distinguish the alternatives. A plan-only request ends before building. With no open decision use [feature](feature.md).
2. After approval use an isolated scratch location. Compare options with the same inputs and constraints. For UI, label switchable variants and keep viewport and content fixed. For timing, exercise the actual workload.
3. Drive the interaction or record output and timings. Compare evidence, costs and limitations. Leave production files untouched.

Return the artifact location, observations and recommendation. Proceed to production work only when it is in scope.

## runtime-forensics | Runtime forensics | Diagnose a live CPU, memory or rendering symptom

1. Define a reproduction window and capture the live signal with an available profiler. Use a local authorized target. Avoid capturing unrelated personal data. Record workload, timestamps, build and tool settings.
2. Narrow CPU samples to the hot stack, retained objects to the retaining path, or rendering events to scheduling and frames. Reduce large captures locally before summarizing.
3. Test the mechanism with an isolated comparison or an authorized reversible probe. Restore the probe and verify the target state. Never patch a live production process as a diagnostic shortcut.
4. Map observations to source, symbols and lines. If a capture already exists, use [trace forensics](trace-forensics.md).

Deliver the diagnosis, evidence paths, confidence and unresolved alternatives. A repair requires a request for changes.

## trace-forensics | Trace forensics | Analyze an existing capture without rerunning the workload

1. Preserve the input and identify its format, units, sampling interval and symbol information. Read it with a suitable parser. Keep derived data separate.
2. Reduce large traces into queryable samples, frames, events or heap nodes. For CPU separate self and inclusive time. For leaks follow retainers to roots. For a hang inspect thread waits.
3. Map the dominant evidence to a source location, keeping unresolved frames explicit. Compare paired captures only for comparable workloads. Without confirmation present the strongest supported hypothesis.

Deliver the artifact, queries or frames, cited evidence and uncertainty. Do not modify the app.

## visual-parity | Visual parity | Match an approved baseline across component states

1. Freeze baseline images, harness, fixtures, dimensions, scale, fonts, timing and relevant interaction states. Missing or disputed references require resolution before a parity claim.
2. After approval migrate shared primitives first, then compare one component at a time. Keep baseline and harness unchanged. Use disjoint ownership if parallel work is authorized.
3. Capture the same states and produce a pixel diff for each. For exact parity require zero differing pixels. Investigate nonzero regions and stop at the agreed budget or checkpoint. Never weaken comparison thresholds to make a result pass.

Return the per-state counts, baseline and diff paths, environment and remaining mismatches.

## authoring-a-skill | Authoring a skill | Create or revise a Codex skill

1. Identify the requested trigger, exclusions, example input, expected result and target scope. Use `$skill-creator` when available. For generated files, edit the generator or its templates.
2. Keep a concise `SKILL.md` with valid YAML name and description. Place detailed optional material in linked references and repeatable logic in scripts. Preserve the intended invocation policy through `agents/openai.yaml`.
3. Validate metadata, relative links, resource paths and examples. Exercise representative positive and negative cases with available tools. For behavior comparisons see [eval](eval.md).

Report the target, trigger, design decisions and actual checks. Keep installation and publication separate from authoring.

## eval | Eval | Compare variants with blinded trials and a frozen rubric

1. Preregister control, variants, tasks, model cells, repeat counts, exclusion rules, costs, success threshold and deterministic checks. Include a negative control for over-triggering. Hold subjective rubrics back from candidates.
2. Use separate sanitized contexts and realistic prompts. Hide variant labels, evaluation purpose and sibling outputs from candidates. A shared conversation is unsuitable for blind trials. Pilot the baseline for floor and ceiling effects.
3. Use [arena](../../arena/SKILL.md) only when fresh, authorized contexts and isolated paths are available. Pair identical task and model cells, repeat noisy trials and report missing cells. If isolation is unavailable, run deterministic checks only and label the comparison unblinded.
4. Grade deterministic checks first. Give a permitted independent judge only neutral labels and the subjective rubric. Swap pair order to test position bias, count reversals as ties and check verbosity bias. Report unavailable independence.
5. Audit adherence using authorized trial logs and artifacts. Count dropouts in all-assigned totals before filtered results. Treat missing evidence of isolation as unknown. Compare the original outputs against the scores yourself.

Return trial counts, variance, exclusions, contamination risks, rubric, blinded examples when appropriate and a recommendation. Never call a self-comparison a blind panel.
