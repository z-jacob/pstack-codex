# 在 Codex 中使用 pstack 工作流程

下列提示词适用于已安装的技能。新版命令行工具可直接从移植工程运行，个人安装使用升级后的文件。

## 先看计划，再分步执行

```text
$poteto-mode 给资源检查工具增加命令预览。先只读检查，比较两种方案，
列出受影响的文件、预期输出和验证方法。展示计划后停下，每一步等我确认。
```

第一轮应给出计划，不改代码。用户确认第一个步骤后，只执行该步骤并报告检查结果。此时“继续”只放行下一步。确认规则由技能指令引导，无法形成客户端强制锁。

## 按任务选流程

从 [poteto-mode](../skills/poteto-mode/SKILL.md#playbooks) 进入，直接描述目标。下表中的流程都在这个技能内部，无须逐个安装。

| 目标 | 适用流程 |
| --- | --- |
| 只读调查、先写计划 | [调查](../skills/poteto-mode/playbooks/investigation.md)、[分阶段计划](../skills/poteto-mode/playbooks/multi-phase-plan.md) |
| 改动代码 | [新增功能](../skills/poteto-mode/playbooks/feature.md)、[修复缺陷](../skills/poteto-mode/playbooks/bug-fix.md)、[重构](../skills/poteto-mode/playbooks/refactoring.md) |
| 收集证据、优化性能 | [现场诊断](../skills/poteto-mode/playbooks/runtime-forensics.md)、[分析已有采样](../skills/poteto-mode/playbooks/trace-forensics.md)、[单次性能优化](../skills/poteto-mode/playbooks/perf-issue.md)、[多轮指标优化](../skills/poteto-mode/playbooks/hillclimb.md) |
| 验证界面或技术方案 | [一次性原型](../skills/poteto-mode/playbooks/prototype.md)、[像素对比](../skills/poteto-mode/playbooks/visual-parity.md) |
| 维护技能 | [编写技能](../skills/poteto-mode/playbooks/authoring-a-skill.md)、[对照评估](../skills/poteto-mode/playbooks/eval.md) |
| 管理长任务 | [恢复任务](../skills/poteto-mode/playbooks/session-pickup.md)、[安全暂停](../skills/poteto-mode/playbooks/pause-safely.md)、[限时自主执行](../skills/poteto-mode/playbooks/autonomous-run.md) |
| 管理拉取请求 | [准备或创建 PR](../skills/poteto-mode/playbooks/opening-a-pr.md)、[跟进检查和评审](../skills/poteto-mode/playbooks/babysit.md)、[验证并按序合并](../skills/poteto-mode/playbooks/shipping.md) |
| 处理一组改动 | [独立改动队列](../skills/poteto-mode/playbooks/autopilot-full.md)、[有依赖的 PR，禁止合并](../skills/poteto-mode/playbooks/autopilot-stack.md) |
| 跨会话任务依赖与验收 | [长期编排](../skills/poteto-mode/playbooks/orchestrate.md) |
| 回收空间 | [工作树审计与清理](../skills/poteto-mode/playbooks/worktree-cleanup.md) |

## 代理与模型

- [poteto-agent](../agents/poteto-agent.toml) 负责一个有明确范围的工程任务。主会话分派工作、把控确认点并复验。
- [comment-sicko](../agents/comment-sicko.toml) 按只读指令审查注释，给出保留、建议删除或待核实的证据。原版直接删除注释的行为已改为建议。
- 两个 TOML 文件都不指定模型或推理强度，实际选择由宿主和会话设置决定。只读要求属于行为指令，代理继承父会话的权限。参见 [Codex 子代理文档](https://learn.chatgpt.com/docs/agent-configuration/subagents)。
- [委派规则](../skills/poteto-mode/references/delegation.md) 区分可用的专用角色、可接收角色说明的普通代理，以及只能由当前会话处理的情况。角色名称不同不能证明模型不同。
- [arena](../skills/arena/SKILL.md) 比较同一目标的候选方案。[swarm](../skills/swarm/SKILL.md) 按范围分工。缺少并行能力时可顺序处理。需要独立复核、盲评或模型竞赛时，能力缺失会留下未通过的检查项。

## 与上游的区别

- PR 工作流依赖可用的代码托管服务接口或命令行工具。只有得到对应授权才发布、回复或合并。进入队列不能算作合并成功。
- 长任务受当前会话、时间或轮次预算限制。PR 监听器在当前进程中轮询，退出后停止，不创建定时任务。
- 清理流程先列清单，保护活跃、未合并、存在未提交内容或状态不明的工作树。不会强制移除，也不会顺带清理模拟器和缓存。
- 22 个流程按固定版本源码逐项改写。转换器将 [复核记录](../scripts/templates/reviewed-sources.json) 与上游锁定清单比对。更新源码时若流程或代理定义变化，需要先复核差异并同步模板。

## 命令行工具

在目标仓库目录中使用 PowerShell。以下命令指向移植工程，适合升级个人安装之前试用。使用 Node.js 24.15 或更高版本和 Git。工具无需 Bun、npm 安装或全局 PATH 改动。

```powershell
$tools = 'E:\pstack-codex\skills\poteto-mode\tools'
node "$tools\watch-pr.ts" --help
node "$tools\worktree-audit.ts" --help
```

### GitHub PR 监听

[watch-pr.ts](../skills/poteto-mode/tools/watch-pr.ts) 在当前进程内运行。Windows 优先使用活动 Codex 用户目录的 `.pstack-codex/tools/gh/bin/gh.exe`，找不到时使用 PATH 中的 `gh`。用 `CODEX_HOME` 指定自定义用户目录。远程查询需要已有的 GitHub 访问权限，工具不会发起登录、评论、重试 CI 或合并 PR。

把下面的编号换成目标仓库的 PR 编号。也可以同时指定 `--owner`、`--repo` 和 `--pr`，省略仓库推断。

```powershell
# 查询一次
node "$tools\watch-pr.ts" --pr 42 --status-only --pretty
# 探测相连的开放 PR 并轮询，等待最多 10 分钟
node "$tools\watch-pr.ts" --pr 42 --stack --timeout 600 --interval 30
# 按从底到顶的顺序跟踪固定队列
node "$tools\watch-pr.ts" --queued-stack --stack-prs 41,42,43 --timeout 900
```

默认输出逐行 JSON，`--pretty` 输出易读表格。`--status-only` 退出码 0 只表示查询成功。普通模式的 READY 表示通过当前检查。队列模式的 COMPLETE 表示队列已合并。轮询默认每 60 秒一次，队列全量扫描默认每 300 秒一次。默认没有总轮询期限，建议传入正数 `--timeout`。期限在轮询之间检查，已发出的外部命令可能延后退出。单条查询的进程超时为 60 秒。按 Ctrl+C 停止。

| 退出码 | 含义 |
| --- | --- |
| 0 | 查询成功、就绪或队列完成，查看实际结果类型 |
| 2 | 合并冲突 |
| 3 | 需处理评审线程 |
| 4 | CI 检查失败 |
| 5 | 轮询超时 |
| 6 | 其他合并条件未满足 |
| 7 | 无法取得可靠状态 |
| 64 | 命令参数有误 |

### 工作树审计

[worktree-audit.ts](../skills/poteto-mode/tools/worktree-audit.ts) 使用本地 Git 引用，不执行 fetch、prune 或删除。将 `main` 换成实际合入目标。没有可用基准提交时会报错。默认按文件总字节数降序列出主工作树和关联工作树，跳过 .git 及符号链接。大仓库可用 `--no-size` 跳过文件遍历。

```powershell
node "$tools\worktree-audit.ts" --base main --no-size
node "$tools\worktree-audit.ts" --base origin/main --json .
```

添加 `--github` 才会查询 GitHub PR。只匹配同仓库分支，最多读取 1000 条，空结果不能证明没有关联 PR。工具不扫描聊天记录，活动状态保持 unknown。hold 表示存在保留理由，review 表示仍需人工复核。两者均不代表获准删除。远端同步状态来自本地缓存，合并判断依据提交祖先关系，压缩合并可能仍显示未合并。
