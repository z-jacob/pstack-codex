# Windows 个人安装验收记录

最新升级结果见 [0.15.51-r1 验收记录](release-r1.zh-CN.md)。下文保留首次安装时的记录。

2026-12-29 已安装 pstack-codex，基线为 pstack 0.15.51。本次安装仅影响个人 Codex 目录，未修改 DramaSort 工程、全局 PATH、系统执行策略或 GitHub 登录状态。

## 实际安装结果

| 检查项 | 结果 |
| --- | --- |
| 安装内容 | 60 个技能、22 个内置流程、2 个代理配置、许可证及私有工具 |
| 桌面版内置 Codex 0.180.0-alpha.5.1 | 在 DramaSort 工作目录查询，60/60 个用户技能路径启用，无同名重叠，无索引错误 |
| Codex CLI 0.120.0 | 同样查到 60/60 个已启用的安装路径，无同名重叠，无索引错误 |
| 代理注册 | 桌面版 `debug prompt-input` 的可用角色清单包含 `poteto-agent` 和 `comment-sicko`。本次没有派发子代理任务或进行跨模型评审 |
| 备份 | 原 `architect` 已移至 `~/.codex/.pstack-codex/originals/skills/architect/`，文件 SHA-256 与安装前相同 |
| 文件校验 | `python -B scripts/validate.py --installed --tools` 通过，包含工具目录内容和原件备份 |
| 计划确认 | 当前对话成功读取新版 [architect](../skills/architect/SKILL.md)。已核对 [poteto-mode 的确认规则](../skills/poteto-mode/SKILL.md#confirmation-and-scope) 和 [计划流程](../skills/poteto-mode/playbooks/multi-phase-plan.md)。本轮已有的技能菜单没有刷新，尚未通过新会话验证模型自动选择和停步行为 |

## 实际工具运行

三个官方安装包都通过长度及 SHA-256 检查。工具位于 `~/.codex/.pstack-codex/tools/`，使用前可参阅[管理指南](management.zh-CN.md)。

- `gh --version` 返回 2.108.0。未执行登录、提交流程或远程 PR 操作。
- `lean --version` 返回 4.34.1，Lake 返回 5.0.0-src。使用已安装 statechart 的 `Clean.lean` 示例现场验证 `Clean.main`，未使用回放文件。运行成功，三个引理和三个证明块均被绘制。
- TLC 1.7.4 使用本机 Java 26.0.1。已安装的 statechart 运行 `Counter.tla` 成功，检查结果包含 4 个状态和 3 次转换。样例的 Low 是初始状态属性，没有作为全状态不变量检查。

## 复验

在工程根目录运行 `python -B scripts/validate.py --installed --tools`。用 `python -B scripts/probe_codex.py <codex.exe 的实际路径> --installed E:\235_DramaSort` 可复查个人技能在该工程中的索引。使用时将占位符替换为带引号的实际路径。该模式只读取真实技能清单，不发起模型任务。
