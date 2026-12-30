# Visual parity

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Freeze baseline images, harness, fixtures, dimensions, scale, fonts, timing and relevant interaction states. Missing or disputed references require resolution before a parity claim.
2. After approval migrate shared primitives first, then compare one component at a time. Keep baseline and harness unchanged. Use disjoint ownership if parallel work is authorized.
3. Capture the same states and produce a pixel diff for each. For exact parity require zero differing pixels. Investigate nonzero regions and stop at the agreed budget or checkpoint. Never weaken comparison thresholds to make a result pass.

Return the per-state counts, baseline and diff paths, environment and remaining mismatches.
