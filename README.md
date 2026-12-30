# pstack-codex

[Windows and plugin packages 0.15.51-r3](docs/release-r3.zh-CN.md). Extract the ZIP and run `pwsh -NoProfile -File .\install.ps1 -Preview` before installing.

Codex adaptation, initially based on [pstack v0.15.51](https://github.com/cursor/plugins/tree/21a2ea88a5d73022a8f8079f6a710399e343113b/pstack). See [中文说明](README.zh-CN.md).

The [generated tree](skills/) contains 60 skill entries. See the [conversion report](docs/conversion-report.md) for per-skill limitations. The [23 playbooks](skills/poteto-mode/SKILL.md#playbooks) and [two TOML agent definitions](agents/) include scoped delegation and confirmation checkpoints. See the [local installation and runtime checks](docs/installation.zh-CN.md).

See the [Windows compatibility report](docs/compatibility.md) for the two local Codex builds, runtime checks and open verification items.

## Installation options

Use the lightweight plugin ZIP with the local marketplace or install project skills with `pwsh -File ./install.ps1 -Project PATH`. Choose one scope per project. For the managed user installation see below. [Release checks](scripts/acceptance.py) run offline with Python, Node, Git and the dependencies installed. Model evaluation is opt-in. [Upstream coverage](docs/upstream-coverage.md) records per-file adaptation decisions.

## Management

[Benny](automations/benny/README.md) ships as a disabled automation pack outside the 60 public skills. Run `python -B automations/benny/preview.py` for a synthetic report. The preview never connects to a service or edits a project.

The [workflow tools](docs/workflows.zh-CN.md#命令行工具) use Node.js 24.15+ and the managed GitHub CLI where available. Run `python -B scripts/validate.py --workflow-tools` for an offline startup check. Existing personal installations require a separate upgrade.

Windows x64 installs include private copies of gh, Lean with Lake, and TLC by default (868.3 MB download, Java 11+ required). Use `-SkipTools` to omit them. Run `python -B scripts/validate.py` for static checks or `pwsh -NoProfile -File ./scripts/install.ps1 -Preview` for a no-write installation preview. See the [management guide](docs/management.zh-CN.md) for conflicts, recovery and updates. The [lock file](upstream.lock.json) identifies the active source revision.

## Rebuild

Use Python 3.11 with the dependencies in `requirements.txt`. From the repository root run the following commands.

```powershell
python -B scripts/convert.py
python -B scripts/convert.py --check
python -B -m unittest discover -s tests -v
```

The generator reads the local snapshot pinned in `upstream.lock.json`. Edit the adapter or templates in `scripts/` and regenerate. The generator checks for conflicting local changes before writing. It does not install skills.

Upstream code is copyright 2026 Lauren Tan, released under the [MIT license](LICENSE).
