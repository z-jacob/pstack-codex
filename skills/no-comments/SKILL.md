---
name: no-comments
description: "Review redundant and stale comments within a diff. Preserve meaningful constraints."
---

# Review comments in scope

Use the named files or the current diff. Trace every candidate to the behavior it describes. Preserve legal notices, public contracts, tool directives, suppressions, and non-obvious constraints. Verify why a constraint exists with [why](../why/SKILL.md) when the history matters.

For an authorized independent pass, use the `comment-sicko` role under the [delegation rules](../poteto-mode/references/delegation.md). Its [review brief](../poteto-mode/references/comment-sicko.md) is also available for a direct read-only pass. A suggested deletion requires evidence and separate scope to edit.

Group findings into redundant narration, stale explanations, and constraints worth encoding in tests or types. Report uncertain cases. If an independent reviewer is unavailable, label this as a direct review.

For an approved cleanup, remove only verified redundant or stale comments. Keep behavior changes separate. For a proposed redesign consult [architect](../architect/SKILL.md) and show the plan first. Review the final diff for accidental code changes and run relevant lint or tests. Report preserved constraints and outstanding issues.
