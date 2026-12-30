# Feature

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Trace an example from the caller to the user-visible result. Capture today's behavior and the acceptance criteria. Name the contract, the owner of mutable state and the data shape using [model the domain](../../principle-model-the-domain/SKILL.md).
2. Compare two viable designs with [architect](../../architect/SKILL.md). Show the preferred shape, alternatives, files and checks. Identify blocking prerequisites, independent slices, shared writes and the smallest safe unit. Stop here when approval is required.
3. Implement the approved unit with one owner for coupled changes. When authorized, assign disjoint slices via [swarm](../../swarm/SKILL.md) or compare isolated alternatives via [arena](../../arena/SKILL.md). Do not use multiple writers for a shared target.
4. Inspect every affected caller, verify the real interaction and cover the prior behavior. Record any inconclusive surface. For disputed designs use [interrogate](../../interrogate/SKILL.md) to reproduce objections. Verify each unit before starting the next.

Report what changed, the chosen design, evidence and gaps. Follow [opening a PR](opening-a-pr.md) only for a requested publication.
