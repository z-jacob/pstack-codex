# Benny for Codex

Benny 是独立的自动化说明包。三个配套技能按文件路径读取，默认关闭，不注册到主技能菜单。先阅读 [入口规则](FOR_AGENTS.md) 和 [配置流程](skills/setup-benny/SKILL.md)。

## 离线演练

在本目录使用 Python 3.11 和 PyYAML 6 运行以下命令。内置样例使用虚构的频道和身份，不会连接任何外部服务。

```powershell
python -B preview.py
python -B preview.py --event examples/issue.json
```

预览仅根据输入证据计算建议，不读取真实 Slack 消息、不截图、不创建工单、不修改代码。它不会自动判断自然语言或替代现场验收。样例中的分类、去重结果、复现证据和身份均为模拟数据。可在包外另存 JSON，调整 `triage`、`verdicts` 和 `repro`。使用 `--config` 指定另存的配置。预览即使读取已启用的配置也不会发起外部操作。

## 导出到目标仓库

在移植工程根目录运行以下命令，将示例路径换成目标 Git 仓库根目录。第一条只预览，第二条仅在获得授权后使用。

```powershell
python -B scripts/benny.py --repo 'D:\Example'
python -B scripts/benny.py --repo 'D:\Example' --apply
```

目标为 `.pstack/benny/`。只补充缺少的文件，遇到同名内容不同会整批停止。保留其他文件，不自动提交。把 [配置样例](templates/configuration.example.yaml)、[路由样例](skills/triage-issue-reports/references/routing.example.md) 和 [功能地图](skills/reproduce-and-fix-issues/references/feature-map.example.md) 的工作副本放在包外。保留 `automations.enabled: false`，直到事件适配器、授权和线程测试全部完成。

[问题分类](skills/triage-issue-reports/SKILL.md) 与 [复现和修复](skills/reproduce-and-fix-issues/SKILL.md) 各有一份提示模板。接入时需要支持 Slack 顶层消息事件的外部执行环境、工单适配器和可驱动真实界面的测试环境。安装包不会创建机器人或后台任务。
