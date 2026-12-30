# Runtime forensics

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Define a reproduction window and capture the live signal with an available profiler. Use a local authorized target. Avoid capturing unrelated personal data. Record workload, timestamps, build and tool settings.
2. Narrow CPU samples to the hot stack, retained objects to the retaining path, or rendering events to scheduling and frames. Reduce large captures locally before summarizing.
3. Test the mechanism with an isolated comparison or an authorized reversible probe. Restore the probe and verify the target state. Never patch a live production process as a diagnostic shortcut.
4. Map observations to source, symbols and lines. If a capture already exists, use [trace forensics](trace-forensics.md).

Deliver the diagnosis, evidence paths, confidence and unresolved alternatives. A repair requires a request for changes.
