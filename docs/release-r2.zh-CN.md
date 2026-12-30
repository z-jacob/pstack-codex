# pstack-codex 0.15.51-r2

保留上游 0.15.51 的 60 个主技能、22 个工作流程和 2 个角色。新增本地 Orchestrate 工作流程。上一版的现场记录保留在 [r1](release-r1.zh-CN.md)。

## 选择安装范围

同一个项目建议选择一种方式。切换前先核对同名技能的来源，卸载旧版时使用对应的工具。下列操作均从解压后的目录运行。

### 轻量插件

使用名称以 -plugin.zip 结束的发行包。请勿把含有本地缓存或个人文件的开发目录作为插件源。使用提供 plugin 子命令的 Codex 原生 CLI，先检查 codex plugin --help。

~~~powershell
codex plugin marketplace add .
codex plugin add pstack-codex@pstack-local
~~~

新会话中使用技能选择器。移除时先执行 codex plugin remove pstack-codex@pstack-local，再执行 codex plugin marketplace remove pstack-local。插件包含技能和配套资源，命令行助手需要另外准备 Python 或 Node。插件不会注册个人代理或启用 Benny。

### 项目级技能

使用完整 ZIP，准备 Python 3.11+ 和 PowerShell 7。选择已存在的目标项目。

~~~powershell
$repo = 'D:\projects\demo'
pwsh -File ./install.ps1 -Project $repo -Preview
pwsh -File ./install.ps1 -Project $repo
python -B scripts/validate.py --project $repo --workflow-tools
pwsh -File ./scripts/uninstall.ps1 -Project $repo
~~~

管理记录位于目标项目的 .agents/.pstack-codex。个人目录中有同名技能时默认停止，明确接受并存可使用 -AllowShadow。该开关不会覆盖项目中已有文件。插件缓存重名需在客户端单独核对。

### 个人安装

参见[管理指南](management.zh-CN.md)。使用 -SkipTools 可跳过大型工具的首次下载。安装前先用 -Preview 核对。不要混用 -CodexHome 和 -Project。

## 阶段 16 和 17

[策略表](../scripts/templates/upstream-policy.tsv)为每个源路径指定策略。[适配清单](upstream-coverage.md)记录用途和直接输出。sync 保留内容，transform 使用通用转换，patch 使用 Python 专用改写，adapt 包含重做的流程和需保护的脚本，skip 仅保留原始快照。新增和删除路径必须复核。patch 和 adapt 的批准值来自逐文件 SHA-256，更新前先检查差异并调整规则，工作流程和 Benny 还需复核各自的 reviewed 清单。运行转换器后校验，避免直接改生成文件。

comment-sicko 声明只读沙箱。确认客户版本支持该字段。角色说明、宿主实际权限和独立评审是三个单独的验收项。

## 阶段 18

[场景约束](../tests/contracts.tsv)与技能和工作流程场景逐项配对。python -B scripts/evaluate.py 检查文档关键内容和预期停止点。使用 --traces 文件名核对观察记录。JSONL 每行包含 case（例如 skill/architect）、route、actions、stop 和 evidence。stop 使用约束表中的期望值。外部变更需要 approval_id，声明独立评审时要记录 workers。观察记录需来自实际执行，检查器无法自行验证证据真伪。

~~~powershell
python -B scripts/check_plan.py docs/sample-plan.md
python -B scripts/acceptance.py
python -B scripts/acceptance.py --codex $exe
python -B scripts/live_check.py $exe --case architect --case poteto-mode
~~~

$exe 指向原生 Codex 可执行文件。acceptance 的 --codex 额外验证发现、临时插件安装卸载和宿主读写隔离。最后一条命令需要已登录会话，使用模型额度。可重复指定 --case 选择 arena、setup-pstack、swarm、comment-sicko。真实会话通过标准输入提供技能正文和样例，检查回答和临时目录指纹，不能证明自动路由或命名代理已被调度。

## 阶段 19

[计划样例](sample-plan.md)使用一个 JSON 代码块，也可以直接提供 JSON 文件。文件写入范围使用相对路径，重叠范围须声明依赖。编排器只记录任务、授权和验收，不启动后台执行者。另行验证实际身份、工作树和证据。每次尝试使用独立标识，超时恢复前先确认旧执行者已停止。

~~~powershell
$tools = 'skills/poteto-mode/tools'
python -B "$tools/preferences.py" --project $repo set --approval step
python -B "$tools/preferences.py" --project $repo show
$db = Join-Path $HOME 'pstack-demo.sqlite'
$coordinator = "$tools/orchestrate.py"
python -B $coordinator $db init --plan docs/sample-plan.md --slots 2
python -B $coordinator $db status
~~~

确认批准后使用 approve cli --actor USER --evidence REF。使用 start cli --actor OWNER 获取 attempt。完成后使用 submit cli --actor OWNER --token ATTEMPT --evidence REF，另一位复核者以相同参数格式执行 accept 或 reject。替换示例中的占位符，验收引用应包含提交号、测试命令和实际结果。pause 暂停新派发，resume 恢复。失败使用 fail，超时使用 recover，确认可重试后用 retry。详细规则见[编排流程](../skills/poteto-mode/playbooks/orchestrate.md)。项目偏好存放在 .pstack/preferences.json，reset 仅清除选中层级。当前指令和会话优先于项目、个人和内置默认值。

## 阶段 20

python -B scripts/upstream_check.py --report upstream-diff.md 预览上游变化。可用 --archive 指定本地 GitHub ZIP。--prepare-pr 仅在一次性副本中使用，它会应用候选版本并更新插件版本号。全量预览及本地应用参见[管理指南](management.zh-CN.md)。

- Windows checks 在 PR 和 main 推送时执行离线验收。没有源码缓存时会跳过可选的 ZIP 往返测试。
- Upstream review 每天 UTC 04:17 或手动运行。检查失败时查看 upstream-report 产物。有合格变化时，在 main 上由独立的写入任务创建或更新 automation/pstack-upstream 分支的 PR。需要仓库允许 GitHub Actions 创建 PR。不会自动合并。
- Tagged release 在推送匹配插件版本的标签（如 v0.15.51-r2）后执行验收、核对校验值并发布两个 ZIP 和校验文件。默认分支需要先包含工作流。
- [Benny 操作记录](../automations/benny/README.md#ledger)使用独立的私有 SQLite 文件。自动化默认关闭，预览仍无外部写入。

本地构建需要安装 requirements.txt，并提供 Node.js 24.15+ 和 Git。完整验收还会运行两个 statechart 测试组，重复构建并比较两个 ZIP 的 SHA-256，在临时目录执行跳过大型工具的安装和卸载。外部发布和真实工单操作不属于本地验收。
