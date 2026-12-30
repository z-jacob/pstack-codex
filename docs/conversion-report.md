# Codex 技能转换报告

基于 [pstack 0.15.51](https://github.com/cursor/plugins/tree/21a2ea88a5d73022a8f8079f6a710399e343113b/pstack)，共生成 60 个技能。
已检查 277 处本地 Markdown 链接。59 个技能保留显式调用策略，其余沿用 Codex 默认触发方式。

## 当前范围

本报告记录静态转换结果。安装、客户端实际调用和外部依赖验证另行进行。
poteto-mode 使用原版插件标志和黄色界面配置，具体显示取决于客户端。技能正文保留英文，使用 `$技能名` 调用。
已生成 23 个[工作流程](../skills/poteto-mode/SKILL.md#playbooks)和 2 个[代理配置](../agents/)。详见[工作流程说明](workflows.zh-CN.md)。
代理未固定模型。没有授权、没有委派工具或缺少独立环境时，明确报告缺口。顺序处理不能替代独立验收。
提供 [GitHub PR 监听器](../skills/poteto-mode/tools/watch-pr.ts) 和[工作树审计工具](../skills/poteto-mode/tools/worktree-audit.ts)。按需运行，不创建定时任务。
[Benny](../automations/benny/README.md) 包含 3 个独立配套技能及 2 份提示模板，默认关闭。未注册 Slack 触发器或启用外部操作。

## 技能清单

| 技能 | 触发方式 | 转换说明 |
| --- | --- | --- |
| [architect](../skills/architect/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [arena](../skills/arena/SKILL.md) | 显式 | 并行与独立评审取决于当前会话，允许顺序比较 |
| [automate-me](../skills/automate-me/SKILL.md) | 显式 | 仅使用获准的项目对话和用户提供的材料 |
| [benchmark-checklist](../skills/benchmark-checklist/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [blast-radius](../skills/blast-radius/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [bro](../skills/bro/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [correct](../skills/correct/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [create-formal-verification-skill](../skills/create-formal-verification-skill/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [create-verification-skill](../skills/create-verification-skill/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [figure-it-out](../skills/figure-it-out/SKILL.md) | 显式 | 遵守用户确认点，委派取决于会话能力 |
| [how](../skills/how/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [in-your-own-words](../skills/in-your-own-words/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [interrogate](../skills/interrogate/SKILL.md) | 显式 | 无独立评审时只报告本地复现的结果 |
| [ketchup](../skills/ketchup/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [ketchup-video](../skills/ketchup-video/SKILL.md) | 显式 | Windows 下显式指定字体，需视频渲染和逐帧检查工具 |
| [maintain-formal-verification-skill](../skills/maintain-formal-verification-skill/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [maintain-verification-skill](../skills/maintain-verification-skill/SKILL.md) | 显式 | 默认顺序审查，实测需要项目运行环境 |
| [make-bot-ui](../skills/make-bot-ui/SKILL.md) | 显式 | 仅支持已有 webhook 或本地模拟，不创建云端例程 |
| [no-comments](../skills/no-comments/SKILL.md) | 显式 | 可调用 comment-sicko 做只读审查，无法独立复核时会说明 |
| [no-prose](../skills/no-prose/SKILL.md) | 显式 | 盲测需要独立环境，缺少隔离时只做有依据的对照 |
| [poteto-help](../skills/poteto-help/SKILL.md) | 显式 | 提供技能索引和工作流程入口 |
| [poteto-mode](../skills/poteto-mode/SKILL.md) | 显式 | 已接入 23 个工作流程，实际委派取决于宿主能力及授权 |
| [principle-attack-the-premise](../skills/principle-attack-the-premise/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-boundary-discipline](../skills/principle-boundary-discipline/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-build-the-lever](../skills/principle-build-the-lever/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-encode-lessons-in-structure](../skills/principle-encode-lessons-in-structure/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-exhaust-the-design-space](../skills/principle-exhaust-the-design-space/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-experience-first](../skills/principle-experience-first/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-explain-the-number](../skills/principle-explain-the-number/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-fix-root-causes](../skills/principle-fix-root-causes/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-foundational-thinking](../skills/principle-foundational-thinking/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-guard-the-context-window](../skills/principle-guard-the-context-window/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-laziness-protocol](../skills/principle-laziness-protocol/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-make-operations-idempotent](../skills/principle-make-operations-idempotent/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-migrate-callers-then-delete-legacy-apis](../skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-minimize-reader-load](../skills/principle-minimize-reader-load/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-model-the-domain](../skills/principle-model-the-domain/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-never-block-on-the-human](../skills/principle-never-block-on-the-human/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-outcome-oriented-execution](../skills/principle-outcome-oriented-execution/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-prove-it-works](../skills/principle-prove-it-works/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-redesign-from-first-principles](../skills/principle-redesign-from-first-principles/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-separate-before-serializing-shared-state](../skills/principle-separate-before-serializing-shared-state/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-sequence-verifiable-units](../skills/principle-sequence-verifiable-units/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-subtract-before-you-add](../skills/principle-subtract-before-you-add/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-test-behavior-not-implementation](../skills/principle-test-behavior-not-implementation/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [principle-type-system-discipline](../skills/principle-type-system-discipline/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [recall](../skills/recall/SKILL.md) | 显式 | 历史记录范围取决于用户授权和可用数据源 |
| [reflect](../skills/reflect/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [reframe](../skills/reframe/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [setup-pstack](../skills/setup-pstack/SKILL.md) | 默认 | 默认使用会话偏好，可显式保存独立的用户设置，不修改 Codex 全局规则 |
| [sharpen](../skills/sharpen/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [show-me-your-work](../skills/show-me-your-work/SKILL.md) | 显式 | Windows 可用 Git Bash 写日志，跨模型审计取决于授权和工具 |
| [statechart](../skills/statechart/SKILL.md) | 显式 | 须另行检查运行时、TLC 或 Lean 工具链 |
| [swarm](../skills/swarm/SKILL.md) | 显式 | 可顺序分片，不保证云端隔离或模型竞赛 |
| [tdd](../skills/tdd/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [teach](../skills/teach/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [technical-writing](../skills/technical-writing/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [typescript-best-practices](../skills/typescript-best-practices/SKILL.md) | 显式 | poteto-mode 按文件后缀路由，不注册全局路径触发器 |
| [unslop](../skills/unslop/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
| [why](../skills/why/SKILL.md) | 显式 | 保留原工作方法，已检查格式及链接 |
