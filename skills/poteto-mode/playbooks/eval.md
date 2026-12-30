# Eval

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Preregister control, variants, tasks, model cells, repeat counts, exclusion rules, costs, success threshold and deterministic checks. Include a negative control for over-triggering. Hold subjective rubrics back from candidates.
2. Use separate sanitized contexts and realistic prompts. Hide variant labels, evaluation purpose and sibling outputs from candidates. A shared conversation is unsuitable for blind trials. Pilot the baseline for floor and ceiling effects.
3. Use [arena](../../arena/SKILL.md) only when fresh, authorized contexts and isolated paths are available. Pair identical task and model cells, repeat noisy trials and report missing cells. If isolation is unavailable, run deterministic checks only and label the comparison unblinded.
4. Grade deterministic checks first. Give a permitted independent judge only neutral labels and the subjective rubric. Swap pair order to test position bias, count reversals as ties and check verbosity bias. Report unavailable independence.
5. Audit adherence using authorized trial logs and artifacts. Count dropouts in all-assigned totals before filtered results. Treat missing evidence of isolation as unknown. Compare the original outputs against the scores yourself.

Return trial counts, variance, exclusions, contamination risks, rubric, blinded examples when appropriate and a recommendation. Never call a self-comparison a blind panel.
