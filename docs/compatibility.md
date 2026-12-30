# pstack-codex 安装前兼容性报告

本页为初始记录。当前版本和已解决问题见 [r1 验收报告](release-r1.zh-CN.md)。

本文件保留安装前的检查结果。本机现已完成个人安装，工具与客户端的最新实测见[安装验收记录](installation.zh-CN.md)。

本次检查基于 [pstack 0.15.51](https://github.com/cursor/plugins/tree/21a2ea88a5d73022a8f8079f6a710399e343113b/pstack) 和本机 Windows 环境。**可以进入个人安装和实机验收阶段。** 两套本地 Codex 都能发现 60 个技能。尚未将整套文件装进个人配置，也没有让模型执行这 60 个技能、启动代理或操作远程仓库。

## 安装流程补充

以下结果记录安装前的机器状态。后续已把 gh 2.108.0、Lean 4.34.1 和 TLC 1.7.4 加入 Windows x64 默认安装流程，见[管理指南](management.zh-CN.md)。已核对下载地址、归档目录、版本和本机 Java，实际下载后的文件校验、工具启动及个人安装仍待执行。原隔离安装测试只覆盖基础套件。

## 客户端检查

使用 [probe_codex.py](../scripts/probe_codex.py) 启动本机 Codex 的 [app-server](https://developers.openai.com/codex/app-server/)，在临时目录下分别放置技能入口和触发策略。脚本只请求初始化和技能清单，按源路径、名称、启用状态核对返回值。测试期间不使用个人凭据、个人配置或模型请求。

| 本机程序 | 临时项目 `.agents/skills` | 隔离的 `CODEX_HOME/skills` | 技能索引错误 |
| --- | --- | --- | --- |
| 桌面版内置 Codex 0.180.0-alpha.5.1 | 60/60 | 60/60 | 0 |
| PATH 中 Codex CLI 0.120.0 | 60/60 | 60/60 | 0 |

两个版本均返回全部条目为 enabled。根据 [Codex 技能文档](https://developers.openai.com/codex/skills/)，显式调用策略控制自动选择。59 个技能保留 `allow_implicit_invocation: false`，只有 `setup-pstack` 使用默认策略。本次没有验证模型是否按策略触发，也没有检查桌面界面中的展示效果。

[poteto-agent](../agents/poteto-agent.toml) 和 [comment-sicko](../agents/comment-sicko.toml) 均通过 TOML 解析，包含 [Codex 自定义代理文档](https://developers.openai.com/codex/subagents/) 列出的三个必需字段。原生角色和普通代理备用说明一致。两个文件均未强制指定模型或沙箱。角色注册、实际委派、跨模型评审和权限继承仍待实测。不能从技能清单推断旧版 CLI 支持专用角色。

## 60 个技能的适用范围

以下按工作方法所需的额外条件分类。分类描述适配范围，不是运行通过率。每个技能的具体入口及转换说明见[转换清单](conversion-report.md)。

| 分类 | 技能 | 本次判断 |
| --- | --- | --- |
| 基础支持 | [24 个工程原则](../skills/poteto-mode/SKILL.md#principles) | 可作为局部指导，按需读取。委派和操作权限仍受会话限制。 |
| 基础支持 | `architect`、`benchmark-checklist`、`blast-radius`、`correct`、`how`、`tdd`、`typescript-best-practices`、`why` | 可以用本地文件、历史和项目已有测试开展工作。没有测试环境时须说明缺失证据。 |
| 基础支持 | `bro`、`in-your-own-words`、`ketchup`、`poteto-help`、`reflect`、`sharpen`、`teach`、`technical-writing`、`unslop` | 使用当前对话和已有材料。`reflect` 在编辑前要求确认。 |
| 条件支持 | `poteto-mode`、`setup-pstack`、`figure-it-out` | 有任务路由及分步确认指令。会话偏好不改全局配置，确认点不是系统强制锁。 |
| 条件支持 | `arena`、`swarm`、`interrogate`、`no-comments`、`no-prose` | 实际并行、独立评审和盲测取决于授权及宿主隔离能力。顺序检查不能记为多模型评审。 |
| 条件支持 | `automate-me`、`recall`、`reframe` | 仅使用授权历史或可核实的资料。创建技能依赖内置 `skill-creator`，本机已找到。 |
| 条件支持 | `create-verification-skill`、`maintain-verification-skill`、`create-formal-verification-skill`、`maintain-formal-verification-skill` | 需要具体应用、验证目标和相应工具链。未运行 DramaSort 或 Unity。 |
| 条件支持 | `show-me-your-work`、`ketchup-video`、`statechart`、`make-bot-ui` | 日志及视频已有局部实测。图表仅测了离线回放。Webhook 需要已有服务或本地模拟。 |

### 尚未提供或本机缺失

- 没有移植 Cursor 云代理、后台循环命令、Bugbot 启动与配置、例程创建或密钥卡片。现有评审意见可以作为输入。
- 后续工程版已加入 [Benny 离线包](../automations/benny/README.md)。配置、分类和复现修复流程按文件读取，未创建 Slack 订阅、工单或 PR。三个文件不参与主技能索引。
- 未发现 `gh` 或 `origin` 命令。需要可用的托管平台接口或 CLI 才能创建、监控或合并 PR。未对外发布、发送消息或修改分支。
- 未发现 `mise`、`lean`、`lake` 或 `tlc` 命令，`TLA2TOOLS` 和 `LEAN_SYSROOT` 也未设置。未执行 TLC 模型检查或 Lean 实时证明。上游 Lean 自动下载平台表仅包含 macOS 和 Linux。

## 文件和流程检查

- [源码锁定清单](../upstream.lock.json) 中的 645 个文件和许可证均通过校验。重建比对覆盖 653 个生成文件，包含生成清单自身。60 个入口通过本机 `quick_validate.py`。
- 逐条检查 212 个本地 Markdown 链接。从 [poteto-help](../skills/poteto-help/SKILL.md) 出发可到达 60 个技能和全部 [22 个流程](workflows.zh-CN.md)。工作流程与原始文件一一对应。
- 扫描 135 个 Markdown 文件、59 个 YAML 策略文件和 2 个 TOML 代理文件，未发现检查规则覆盖的 Cursor 专用命令或配置路径。全部技能和代理资源中，独立词 `cursor` 只出现在 [statechart 的 package.json](../skills/statechart/scripts/package.json) 包名 `@cursor-skill/statechart` 中。它是保留的上游元数据。
- 校验任务路由、先计划再确认、暂停时不自动提交、禁止自动合并的流程、独立性不足时的处理和工具缺失提示。这些检查覆盖指令与链接，只有执行真实任务后才能验收行为。
- 本阶段补充 Windows 日志、字体和证明工具链说明，收紧 `figure-it-out` 的计划确认点及日志提交条件。已写入[转换规则](../scripts/adapt.py)，重新生成后仍保留。

## Windows 依赖和实际结果

| 组件 | 观察结果 | 适用范围 |
| --- | --- | --- |
| Python 3.11.0、PyYAML 6.0.3、Git 2.47.1、ripgrep 15.2.0 | 已找到 | 转换、校验和源码检查通过。Python 自带 SQLite 3.38.4，未发现独立 sqlite3 命令。 |
| PowerShell 7.7.0 | 隔离安装、校验、卸载、恢复已通过 | 本机 Windows PowerShell 5.1 拒绝运行脚本。使用 pwsh 或 Python，不改系统策略。 |
| Git Bash 5.2.37 | 两次写入同一个带空格路径的 TSV，表头只出现一次，制表符清理及公式前缀转义通过 | Bash 不在当前 PATH。可直接使用 `C:\Program Files\Git\bin\bash.exe`。 |
| Node.js 24.15.0、Java 26.0.1 | Node 通过 `messages.test.ts` 和 `lean-steps.test.ts` 共 16 项测试 | 使用自带 BranchFold 样本回放，生成 `lemmas.mmd` 和 `proof.mmd`。回放没有运行 Lean。 |
| FFmpeg 和 FFprobe 9.0.1 | H.264 编码与逐帧读取通过 | 自动字体查找报错。显式指定 `C:\Windows\Fonts\msyh.ttc` 后，一秒四帧的中文文字样片成功编码并解码，首帧检测到非背景像素。未验收完整视频工作流。 |

## 复验和下一阶段

在工程根目录执行下列只读检查。最后一项仅适用于 Node 环境。

```powershell
python -B scripts/validate.py
python -B -m unittest discover -s tests -v
node --disable-warning=ExperimentalWarning --test skills/statechart/scripts/test/messages.test.ts skills/statechart/scripts/test/lean-steps.test.ts
```

用 `python -B scripts/probe_codex.py 源程序路径` 复验索引。将参数替换为受信任的原生 `codex.exe` 完整路径。该工具会在临时目录生成测试入口，不调用安装工具。

下一阶段先按[管理指南](management.zh-CN.md)预览目标目录。个人目录已有单独安装的 `architect`，默认安装会停止。确认备份替换后，再核对安装记录和客户端实际载入路径。先用只读请求验证计划模式，再分别检查代理注册、调用和降级行为。
