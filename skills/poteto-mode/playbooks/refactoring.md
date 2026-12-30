# Refactoring

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Pin behavior with representative inputs, snapshots or a characterization harness before moving code. Preserve edge cases, error semantics and externally supported interfaces.
2. Name the missing structure and compare the module or type boundaries with [architect](../../architect/SKILL.md). Identify branches or invalid states the change removes. Separate feature requests and defects from this refactor.
3. After the relevant approval, remove dead paths in scope and migrate in small units. Keep the same checks green. For internal API changes inspect all consumers, string references, generated paths and docs before removing obsolete entry points.
4. Compare old and new results on the actual artifact, including failures. Review the diff for unintended behavior changes and explain the reduction in reader effort. Back out only your own unsupported edits.

Report the contract, equivalence evidence, remaining risks and any behavior changes that require a separate decision.
