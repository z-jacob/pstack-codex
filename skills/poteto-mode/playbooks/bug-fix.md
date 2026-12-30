# Bug fix

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Capture a minimal input, expected behavior, observed failure, revision and environment. Exercise the affected surface. If blocked, narrow the trigger and name the missing prerequisite.
2. Trace the relevant code and regression history via [why](../../why/SKILL.md). List competing explanations, test the most discriminating split and eliminate hypotheses using observations. Separate a proven mechanism from a suspected one.
3. State the proposed repair and affected contracts. Use [architect](../../architect/SKILL.md) across boundaries. Wait at the agreed checkpoint. Use [tdd](../../tdd/SKILL.md) for a cheap local regression path and confirm the intended failure before fixing.
4. Apply the smallest supported change. Remove only your own temporary instrumentation. Re-run the original repro on the same surface, then nearby checks. A unit test cannot substitute for an unavailable real-world reproduction.

Report cause, before and after evidence, regression coverage and unverified behavior. Separate unrelated defects.
