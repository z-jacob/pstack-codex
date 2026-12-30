# pstack-codex

**当前版本 0.15.51-r3**　[插件与项目安装、编排、验证和自动更新](docs/release-r3.zh-CN.md) · [中文使用指南](skills/poteto-help/references/guide.md) · [偏好设置](skills/poteto-mode/references/preferences.md)

本工程用于将 [pstack 0.15.51](https://github.com/cursor/plugins/tree/21a2ea88a5d73022a8f8079f6a710399e343113b/pstack) 适配到 Codex。已生成 [60 个技能](skills/)，旧版的实测记录见[个人安装验收](docs/installation.zh-CN.md)。各项限制见[转换报告](docs/conversion-report.md)。

本机测试结果见[兼容性报告](docs/compatibility.md)。

## 安装方式

轻量插件包只提供技能及其资源。项目级安装使用项目根目录下的 .agents/skills。个人版可安装受管工具、代理和独立的 Benny 包。请先看 [r3 使用说明](docs/release-r3.zh-CN.md)，避免重复安装。维护者可查看[逐文件适配清单](docs/upstream-coverage.md)。

## 管理工具

工程版现含 [PR 监听器和工作树审计工具](docs/workflows.zh-CN.md#命令行工具)。这两个工具使用本机已有的 Node.js，实测版本为 24.15.0。旧版个人安装需要单独升级。用 `python -B scripts/validate.py --workflow-tools` 离线检查当前工程。

[查看安装、验证、更新和恢复说明](docs/management.zh-CN.md)。PowerShell 入口为 [install.ps1](scripts/install.ps1) 和 [uninstall.ps1](scripts/uninstall.ps1)，也可直接运行 [manage.py](scripts/manage.py)。

```powershell
python -B scripts/validate.py
pwsh -NoProfile -File .\scripts\install.ps1 -Preview
```

Windows x64 默认随套件安装 gh 2.108.0、Lean 4.34.1 和 TLC 1.7.4，约下载 868.3 MB。可用 `-SkipTools` 跳过。上面两条命令只检查本地文件和目标目录。预览发现同名条目时会停止，不会覆盖。当前快照版本以 [锁定清单](upstream.lock.json) 为准。

## 初始源码基线

初始提交为 `21a2ea88a5d73022a8f8079f6a710399e343113b`。原作者为 Lauren Tan，保留 [MIT 许可证](LICENSE)。

| 路径 | 内容 |
| --- | --- |
| [upstream/pstack](upstream/pstack/) | 上游原始源码，包含 60 个主技能、22 个工作流程和 2 个代理定义 |
| [upstream/pstack/automations/benny](upstream/pstack/automations/benny/) | 原版 Benny 自动化源码和 3 个配套技能 |
| [automations/benny](automations/benny/README.md) | Codex 版 Benny，含配置、分类和复现修复流程，默认关闭。用 `python -B automations/benny/preview.py` 离线演练 |
| [upstream/scripts](upstream/scripts/) | 上游文档检查脚本和 Claude Code 适配生成器，供移植时参考 |
| [upstream.lock.json](upstream.lock.json) | 来源、提交号、版本、归档 SHA-256 及逐文件校验值和 Git 文件模式 |

## 目录约定

保留 `upstream/` 下的原始文件。转换入口在 [scripts/convert.py](scripts/convert.py)，按技能改写的规则和模板在 [scripts/adapt.py](scripts/adapt.py) 与 [scripts/templates](scripts/templates/)。不要把上游目录整体复制到 Codex 的技能目录。

原始 ZIP 缓存在本地 `.cache/`，不纳入版本控制。可使用清单中的归档地址重新下载，并按文件核对内容。

## 本地生成和检查

在工程根目录运行以下命令。本机已用 Python 3.11 和 PyYAML 6.0.3 验证。换机器可先用 `python -m pip install -r requirements.txt` 准备依赖。

```powershell
python -B scripts/convert.py
python -B scripts/convert.py --check
python -B -m unittest discover -s tests -v
```

第一条命令从固定的本地快照生成技能和报告。第二条只核对文件，第三条运行测试。转换过程不联网，不写入个人技能目录。[update.py](scripts/update.py) 可预览上游更新。只有指定完整提交号和 `--apply` 才会更新工程及重新生成，已安装内容独立管理。

[输出清单](docs/generated-files.json) 记录上次生成文件的 SHA-256。若发现同名冲突或手工修改，生成器在写入前停止。保留需要的改动，将规则写入转换器或模板后再生成。工具不会自动清理旧文件。

## 阅读入口

- [poteto-help](skills/poteto-help/SKILL.md) 按任务查找技能。
- [poteto-mode](skills/poteto-mode/SKILL.md) 提供 23 个工作流程和 24 条工程原则。详见[工作流程与代理说明](docs/workflows.zh-CN.md)。
- [architect](skills/architect/SKILL.md) 用于先比较两种设计，再按约定等待确认。
- [setup-pstack](skills/setup-pstack/SKILL.md) 默认处理会话偏好，可按要求保存用户偏好，不设置全局模型。

技能正文沿用英文。59 个技能通过 `agents/openai.yaml` 保留上游的显式调用策略，只有 `setup-pstack` 沿用默认触发方式。原先单独安装的 `architect` 已备份，卸载套件时会自动恢复。
