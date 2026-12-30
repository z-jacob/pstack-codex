# Trace forensics

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Preserve the input and identify its format, units, sampling interval and symbol information. Read it with a suitable parser. Keep derived data separate.
2. Reduce large traces into queryable samples, frames, events or heap nodes. For CPU separate self and inclusive time. For leaks follow retainers to roots. For a hang inspect thread waits.
3. Map the dominant evidence to a source location, keeping unresolved frames explicit. Compare paired captures only for comparable workloads. Without confirmation present the strongest supported hypothesis.

Deliver the artifact, queries or frames, cited evidence and uncertainty. Do not modify the app.
