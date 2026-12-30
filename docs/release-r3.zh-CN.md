# pstack-codex v0.15.51-r3

本次维护版解决 GitHub Actions 的 Node.js 20 弃用警告和不同换行符导致的安装包校验值差异。上游仍锁定在 pstack 0.15.51，保留 60 个主技能、23 个工作流程和 2 个代理定义。已使用 r2 的用户无需迁移偏好或重建任务数据库。

## 相比 r2 的更新

- Windows CI、标签发布和上游同步工作流改用支持 Node.js 24 的 Action。checkout、setup-python、setup-node 和 upload-artifact 升至 v6，download-artifact 升至 v7，create-pull-request 升至 v8。项目测试仍使用 Node.js 24.15.0。
- 完整包构建时统一项目文本中的 CRLF 和 LF，保留上游锁定文件、根许可证和二进制资源的原始字节。新增混合换行和原始字节保护测试。
- Windows CI 将完整包和轻量包的 SHA-256 写入任务摘要。手动运行时可分别填写 full_sha256 和 plugin_sha256，与任一指定值不一致时任务失败。
- 发行版本号和归档目录更新为 0.15.51-r3。请使用本版配套的校验文件，旧版校验值不适用。

## 选择安装包

| 文件 | 用途 |
| --- | --- |
| pstack-codex-0.15.51-r3.zip | 完整工程、安装器、代理、Benny 和测试。适合个人升级、项目级安装及开发维护 |
| pstack-codex-0.15.51-r3-plugin.zip | Marketplace 轻量插件，仅含技能和配套资源，无需安装大型工具链 |

下载 ZIP 和对应的 .sha256 文件。以下 PowerShell 命令检查完整包，轻量包请替换文件名。

~~~powershell
$file = 'pstack-codex-0.15.51-r3.zip'
$expected = (Get-Content -Raw "$file.sha256").Split(' ')[0]
if ((Get-FileHash $file -Algorithm SHA256).Hash -ne $expected) { throw 'SHA-256 mismatch' }
~~~

### 个人安装或原地升级

在 Windows x64 准备 Python 3.11+ 和 PowerShell 7，进入完整包解压后的工程目录。先预览并确认目标目录，再安装和检查。

~~~powershell
pwsh -File ./install.ps1 -Preview
pwsh -File ./install.ps1
python -B scripts/validate.py --installed --tools --workflow-tools
~~~

默认首次安装会下载约 868 MB 的 gh、Lean 和 TLC，原地升级会复用受管工具。跳过工具下载可加 -SkipTools，复验时去掉 --tools。工作流命令需要 Node.js 24.15+，TLC 需要 Java 11+。项目级安装可使用 -Project 指定项目目录。

### 轻量插件

在支持 plugin 子命令的 Codex CLI 中进入轻量包解压目录，首次安装运行以下命令。已安装个人版时请避免重复注册同名技能。

~~~powershell
codex plugin marketplace add .
codex plugin add pstack-codex@pstack-local
~~~

安装后新建会话，用 $poteto-help 查看任务导航。Benny 保持默认关闭。

## 验证与参考

完整工程可运行 python -B scripts/acceptance.py，覆盖转换一致性、场景约束、Python 与 Node.js 测试、重复构建、临时安装和卸载。可选的源码归档往返测试需要本地缓存。

[安装与工作流程详解](https://github.com/z-jacob/pstack-codex/blob/v0.15.51-r3/docs/release-r2.zh-CN.md) · [对比 r2 与 r3](https://github.com/z-jacob/pstack-codex/compare/v0.15.51-r2...v0.15.51-r3)
