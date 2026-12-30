# Authoring a skill

Follow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). Stop at any pending approval before acting.

1. Identify the requested trigger, exclusions, example input, expected result and target scope. Use `$skill-creator` when available. For generated files, edit the generator or its templates.
2. Keep a concise `SKILL.md` with valid YAML name and description. Place detailed optional material in linked references and repeatable logic in scripts. Preserve the intended invocation policy through `agents/openai.yaml`.
3. Validate metadata, relative links, resource paths and examples. Exercise representative positive and negative cases with available tools. For behavior comparisons see [eval](eval.md).

Report the target, trigger, design decisions and actual checks. Keep installation and publication separate from authoring.
