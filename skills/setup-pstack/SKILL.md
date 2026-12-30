---
name: setup-pstack
description: "Check pstack prerequisites and manage session or opt-in persistent preferences for Codex."
---

# Configure pstack for Codex

1. Find the sibling `SKILL.md` entries beside this skill. Report missing dependencies for the workflow the user wants. The presence of a file alone does not prove the client loaded it.
2. Establish the user's preferred scope, verification budget, and confirmation points. Reuse choices already made. Offer a single-session workflow by default. For a parallel or model-specific request, follow [delegation and model selection](../poteto-mode/references/delegation.md). Record any requested role, available model, fallback and review independence requirement. Distinguish requested settings from observed settings.
3. Read [preferences](../poteto-mode/references/preferences.md) and show effective choices. Apply changes in this chat by default. Save or reset user defaults only on an explicit request and reread the result. Never change the host model or global configuration.
4. If requested, inspect the project's verification skills and recommend [create-verification-skill](../create-verification-skill/SKILL.md) or [create-formal-verification-skill](../create-formal-verification-skill/SKILL.md) when appropriate. Do not generate those skills as a side effect of setup.
5. Offer a low-cost check such as `$architect Compare two designs for a small feature. Stop after the plan.`
