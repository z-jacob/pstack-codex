---
name: arena
description: "Compare independent candidate solutions where available, then synthesize and verify the result."
---

# Arena

Check the user's requested scope and available Codex tools first. Delegate only when authorized. Otherwise work sequentially, label self-review, and report any unmet independence or concurrency requirement. Follow [delegation and model selection](../poteto-mode/references/delegation.md) before dispatch.

Open a checklist with one entry per phase (Frame, Fan out, Cross-judge, Pick, Graft, Verify) before launching anything.

## Phase A: Frame

Every candidate gets the same prompt, so the prompt is the contract.

1. State the artifact each candidate is producing.
2. Derive the rubric, 3-6 concrete gradeable criteria for what success looks like on *this* task. It is the picker's tool in Phase D. Candidates only see the task.
3. Choose at least two independent approaches. Use the session model by default. Name different models only when explicitly requested and available.
4. Give each candidate its own output location (a git worktree where possible, otherwise `<temp>/arena-<slug>/candidate-<n>/`), per the **separate-before-serializing-shared-state** principle skill.

## Phase B: Fan out

For every candidate use the same task and grounding, a separate output path, and a short rationale explaining alternatives. Compare sequential designs if delegation is unavailable.

Record dropouts. Fewer than two viable outputs permit only a single-candidate review. Do not rank or claim consensus.

## Phase C: Cross-judge

When authorized and available, have a read-only independent judge score each anonymous candidate against each criterion. Report if no independent judge or different vendor was available. Continue to Phase D.

## Phase D: Pick a base

Read every candidate end to end before picking. Score each against the rubric criterion by criterion, not on holistic feel, and compare with the cross-judge when Phase C ran one. Agreement on the base confirms the pick. Disagreement means one of you is biased or the rubric was ambiguous. Read both rationales before deciding.

Pick the base a future maintainer can extend most easily without breaking invariants. When two feel tied, prefer the cleaner boundary or smaller API, per the Laziness Protocol.

## Phase E: Graft

Walk each losing candidate once more for what is worth porting into the base, usually one or two things per candidate, not most of it. Fold each graft in by hand, per the **redesign-from-first-principles** principle skill, so the result stays coherent under one mental model. Don't paste mechanically.

If the candidates converge on one shape, that is strong agreement. Note it and ship the consensus shape. No graft is needed. If they wildly diverge, Phase A was under-specified. Reframe and re-run rather than averaging the divergence.

## Phase F: Verify

Verify the synthesized artifact like any other output, per the **prove-it-works** principle skill. If verification finds a problem the arena missed, either Phase A was wrong (re-frame and re-run) or a candidate caught it and you missed the graft (go back to Phase E). Don't paper over it.

## Outputs

One synthesized artifact, with a short synthesis note alongside naming the base and why, the cross-judge's verdict or that Phase C skipped the judge, each graft with its source candidate, what was rejected and why, any convergence or dropouts, and the verification result.

## Related skills

- [principle-prove-it-works](../principle-prove-it-works/SKILL.md)
- [principle-redesign-from-first-principles](../principle-redesign-from-first-principles/SKILL.md)
- [principle-separate-before-serializing-shared-state](../principle-separate-before-serializing-shared-state/SKILL.md)
