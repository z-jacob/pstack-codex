---
name: principle-guard-the-context-window
description: "Scope long outputs and keep evidence locations available. Delegate only within the approved scope."
---

# Guard the Context Window

For long logs, keep the file path, relevant line range and a short summary. Delegate only within approved scope.

**Why:** Context overflow degrades reasoning quality, creates compression artifacts, and halts progress.

**Pattern:**
- **Size phases and cap scope.** Limit files per phase, set turn budgets, account for mechanism costs.
