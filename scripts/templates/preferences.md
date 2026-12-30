# Pstack preferences

Read the saved defaults with `python -B <helper> show` where <helper> is the absolute path to [preferences.py](../tools/preferences.py). It uses the active Codex home, falling back to the user's .codex directory. The file is `.pstack-codex/preferences.json`. An absent file means session defaults. If invalid, report the problem and avoid making assumptions about additional authority.

Current instructions take priority. A preference never grants permission to delegate, publish, edit a project, bypass an approval or select another model. Only use a saved model if the user explicitly requests that model choice and the host offers it. If unavailable, report the gap. Preserve required independence and never label self-review as independent.

- Approval options are inherit, plan-first or step. The last two mean stop after the plan or after each approved unit respectively.
- Small, standard and large describe the desired verification scope. Always run essential checks. With a larger budget include adjacent behavior and additional failure modes when possible.
- Parallelism is an upper bound. Use a single session unless delegation is authorized. For independent review, leave the result pending if no separate reviewer is available.

## Explicit changes

Use these examples only when requested. Pass a model identifier supplied by the user instead of ID. Clear a role with `--model feature=inherit`. Use `set --help` for supported roles. Check the result with show after writing.

```text
python -B <helper> set --approval step --budget standard --parallelism 2
python -B <helper> set --model feature=ID --independent-review
python -B <helper> resolve --role feature --available ID --slots 2 --path src/view.tsx
python -B <helper> reset
```

Resolve is a local comparison, never a claim of availability. Pass the actual list and remaining capacity. Reset only removes the pstack preferences file. Installation and upgrade leave personal preferences intact.

For a named project use --project ROOT before show, resolve, set or reset. Only explicitly set project fields live in .pstack/preferences.json. Model overrides merge by role. Reset removes only that scope. Current instructions and session choices precede project overrides, then user defaults. Inspect untrusted project settings before applying them. These preferences never grant permissions.
