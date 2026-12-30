# Codex 版 pstack 使用指南

## 1. 配置

用 [setup-pstack](../../setup-pstack/SKILL.md) 查看依赖和偏好。明确说“保存到以后会话”才会写入独立设置。详见[偏好说明](../../poteto-mode/references/preferences.md)。

## 2. 选择工作流程

用 [poteto-mode](../../poteto-mode/SKILL.md) 描述结果、验收方法和操作范围。例如“只读调查资源检查失败，先给证据和两个方案，等我确认”。[工作流程索引](../../poteto-mode/SKILL.md#playbooks) 列出 23 种选择。

## 3. 读懂代码

[how](../../how/SKILL.md) 追踪调用和数据变化。[why](../../why/SKILL.md) 结合历史解释约束。缺少提交记录时，把推测和实测分开。

## 4. 比较设计

[architect](../../architect/SKILL.md) 比较两种方案和状态归属。需要独立方案时用 [arena](../../arena/SKILL.md)，先确定评判标准和允许的代理范围。

## 5. 实现与精简

[tdd](../../tdd/SKILL.md) 用可重复的小测试复现问题。[重构流程](../../poteto-mode/playbooks/refactoring.md) 比较精简前后的行为。[unslop](../../unslop/SKILL.md) 只处理文字。

## 6. 验证与交付

[interrogate](../../interrogate/SKILL.md) 检查可复现的风险。[评审经验库](../../poteto-mode/references/bugbot-triage.md) 提供误报和真实缺陷的区分方法。先展示验证结果，发布前确认操作范围。

## 7. 长任务

约定时间、尝试次数、允许写入的路径和停止条件。用[暂停流程](../../poteto-mode/playbooks/pause-safely.md) 保存进度，用[恢复流程](../../poteto-mode/playbooks/session-pickup.md) 对照当前状态继续。关掉进程不会自动启动后台作业。

## 8. 工程原则

从 [24 个原则](../../poteto-mode/SKILL.md#principles) 中选择和决策相关的条目。要求输出具体证据，例如“用相同输入比较修改前后的退出码和控制台内容”。

## 9. 项目定制

使用 [create-verification-skill](../../create-verification-skill/SKILL.md) 记录项目真实验收方法。明确要写入的项目路径和依赖。把个人设置留在托管技能目录外。

## 10. 示例和常见误区

[提示词写法](prompting.md) 和[任务示例](recipes.md) 可以直接改写。没有配置 GitHub、Slack 或图形控制器时，区分模拟结果和真实运行。查看 PR 的状态不会自动批准合并。
