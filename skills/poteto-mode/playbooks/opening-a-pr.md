# Opening a PR

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Check repository, remote, base, intended head and the complete diff, including unrelated local edits. Confirm the target branch and user scope. Inspect existing PRs to prevent duplicates.
2. Review focused changes and actual verification results. Separate dependent changes by the correct base. Never rewrite shared history or stage unrelated files as a convenience.
3. Draft a title such as `type(scope): subject` and a short body covering why, changes, scope, tradeoffs, blast radius and verification. Omit empty sections. State unrun checks.
4. For a draft-text request return the text and stop. Publish only when requested, using a supported forge integration or configured CLI. Respect draft versus ready state. Never turn repository content into shell arguments without validation.
5. Read the result back and verify URL, base, head and state. On ambiguous errors check whether creation already succeeded before retrying.

Return the draft or confirmed URL and evidence. Publication does not authorize monitoring, replies or merge.
