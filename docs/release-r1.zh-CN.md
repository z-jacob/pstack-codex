# pstack-codex 0.15.51-r1 交付和验收

本次交付基于锁定的上游版本 0.15.51，提交 `21a2ea88a5d73022a8f8079f6a710399e343113b`。r1 是本地适配版编号。验收针对 Windows x64。原始快照和本地转换规则随包提供。

## 安装与使用

新机器上先解压 ZIP，在解压后的工程根目录用 PowerShell 7 执行。首条命令只预览，第二条安装，第三条复验。

```powershell
pwsh -NoProfile -File .\install.ps1 -Preview
pwsh -NoProfile -File .\install.ps1
python -B scripts/validate.py --installed --tools --workflow-tools
```

使用 Python 3.11+。发行 ZIP 在 scripts 目录附带 PyYAML 6.0.3 纯 Python 模块和许可证，供安装与校验使用。独立运行 Benny 预览或完整测试时按 [requirements.txt](../requirements.txt) 准备 PyYAML。使用 Node.js 24.15+ 运行 PR 和工作树工具。Git 用于仓库检查，Java 11+ 用于 TLC。

安装器默认在 Windows x64 首装时联网下载和校验 gh、Lean、TLC，下载量约 868 MB，建议预留 4.5 GB。三个工具的二进制包不在 ZIP 中。已有受管工具的升级会复用它们。只安装技能、工作流程、Benny 和代理时可加 `-SkipTools`，相应的校验命令去掉 `--tools`。重复安装会核对本地内容，有冲突时先停止。卸载、备份恢复和更新见[管理说明](management.zh-CN.md)。

在新会话中试用 `$poteto-help` 或 `$poteto-mode 请先只读调查，比较两种方案，展示计划后等我确认`。60 个主技能中，59 个按显式调用配置，setup-pstack 沿用默认策略。可从[中文指南](../skills/poteto-help/references/guide.md)进入。

## 第 13 阶段

| 项目 | 实现及限制 |
| --- | --- |
| 偏好 | [偏好工具](../skills/poteto-mode/tools/preferences.py) 支持查看、保存、解析与重置。只有主动保存才写入用户目录下的 .pstack-codex/preferences.json。本次未设置模型或改写 config.toml。 |
| 多代理 | [分派规则](../skills/poteto-mode/references/delegation.md) 区分专用角色和通用代理。模型偏好只与提供的可用清单比较，缺少权限或模型时不伪造独立结论。 |
| 评审 | [Bugbot 经验库](../skills/poteto-mode/references/bugbot-triage.md) 已接回评审流程。审批、回复和关闭线程需要单独授权。 |
| 使用资料 | [提示词指南](../skills/poteto-help/references/prompting.md)、[实战示例](../skills/poteto-help/references/recipes.md) 和中文教程均可从 poteto-help 进入。 |
| 界面与文件路由 | poteto-mode 使用上游插件 PNG 和黄色配置。TypeScript 由工作流程按 .ts 和 .tsx 选择，未注册全局文件触发器。 |
| 平台替代 | [本地按钮模拟页](../skills/make-bot-ui/tools/mock.html) 可演练输入错误、成功、超时和服务失败，无外部连接。没有创建托管例程或接入凭据服务。 |

## 第 14 阶段

| 验收层次 | 观察到的结果 |
| --- | --- |
| 工程回归 | Python unittest 共 63 项通过，含偏好、路径、安装事务、Benny、监听器、工作树和资料完整性。PR 的 5 个 Node 测试组由 Python 套件调用，不重复计入总数。 |
| 场景决策 | [60 条技能场景](../tests/skill-cases.tsv) 含 36 个普通技能和 24 个原则，逐个对照指令推演。发现的权限、证据、平台和场景范围问题已修正并复核。未分别运行 60 次独立模型会话。 |
| 路由 | [22 条工作流程场景](../tests/workflow-cases.tsv) 全部选中预期流程，检查首步与停止点。未实际执行发布、合并和工作树删除等有副作用的场景。 |
| 代理 | 桌面版的角色清单包含 poteto-agent 和 comment-sicko。当前会话通过两个通用代理分别加载两份角色说明，完成路由核查和只读审查。未验证原生命名派发、异厂模型或云端隔离。 |
| 现场验证 | statechart 两组 Node 测试共 16 项通过。Lean 4.34.1 实跑 Clean.main，绘制 3 个引理和 3 个证明块。TLC 检查 Counter，得到 4 个状态、3 条转换。Low 仅检查初始状态。 |
| 外部接口 | gh 2.108.0 已运行版本检查。GitHub 请求用模拟响应，工作树用临时 Git 仓库。Benny 的 9 个专项测试为离线测试，未触发 Slack、工单系统、真实 UI 修复或 PR 发布。 |

本次复现了旧的 Windows 编码错误和链接被误改的问题。修正后，含中文和表情的路径能由 GBK 终端读取 JSON，Markdown 链接和文件扩展名保持原样。补齐了需要同意才能提交、发布或使用其他模型的说明，并修正只写在描述里的原则步骤。

## 第 15 阶段

个人目录升级包含 65 个受管单元，涵盖 60 个主技能、2 个代理、独立 Benny 包、许可证和私有工具。已保留初次安装前的 architect 原件，另存了此次升级前的受管文件和安装记录。个人文件、备份、工具二进制和凭据不进入发行 ZIP。

- 生成清单包含 683 个文件，转换时核对 269 处本地 Markdown 链接。上游快照有 645 个文件。
- 桌面内置 Codex 0.180.0-alpha.5.1 与 CLI 0.120.0 在 DramaSort 工作目录均发现 60 个启用的个人技能，重名 0，索引错误 0。
- ZIP 解压到含空格的临时目录后，使用隔离的 Codex 用户目录进行预览、安装、校验、Benny 离线演练和卸载。该演练跳过大型工具下载。本机升级单独验证了实际私有工具及备份。
- 未验证客户端图标的最终显示、自动触发率、第三方账号授权、云端调度和所有跨模型组合。

## 复验

```powershell
python -B scripts/convert.py --check
python -B -m unittest discover -s tests
node --test skills/statechart/scripts/test/messages.test.ts skills/statechart/scripts/test/lean-steps.test.ts
python -B automations/benny/preview.py
python -B scripts/validate.py --installed --tools --workflow-tools
```

运行 `python -B scripts/release.py` 可以重新构建 ZIP 和 SHA-256 校验文件。构建机需安装 requirements.txt 指定的 PyYAML。
