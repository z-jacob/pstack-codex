# pstack-codex 管理工具

在工程根目录运行。当前测试环境使用 Python 3.11、PyYAML 6.0.3 和 PowerShell 7。安装和更新需要 [requirements.txt](../requirements.txt) 中的依赖。卸载只用 Python 标准库。

## 先检查，再决定是否安装

```powershell
python -B scripts/validate.py
pwsh -NoProfile -File .\scripts\install.ps1 -Preview
```

第一条命令核对源码锁定清单、许可证、生成内容、技能策略、工作流程链接和代理 TOML。第二条命令预览安装目标。`-WhatIf` 同样只预览。两者都不会启动代理。

默认目标是 `CODEX_HOME` 指定的目录，未设置时为用户主目录下的 `.codex`。用 `-CodexHome 'D:\Sandbox\.codex'` 可指定独立目录。安装、验证、卸载必须指向同一目录。默认安装包括 60 个技能、2 个代理、许可证及下列三项工具，不修改 `config.toml`。冲突检查覆盖目标目录中对应的同名文件夹和代理文件，不检查其他项目或插件里的同名技能。

## 随附工具

Windows x64 默认安装三项固定版本的工具。第一次安装下载约 868.3 MB，解压后约 3.29 GB，建议目标盘至少留出 4.5 GB。预览只显示安装计划，不下载。已有冲突会在下载前拦截。

| 工具 | 官方发布页 | 作用 |
| --- | --- | --- |
| GitHub CLI | [gh 2.108.0](https://github.com/cli/cli/releases/tag/v2.108.0) | 访问 GitHub 的 PR 和检查状态。安装不自动登录、授权或操作仓库。 |
| Lean 和 Lake | [Lean 4.34.1](https://github.com/leanprover/lean4/releases/tag/v4.34.1) | 使用 statechart 支持的固定版本，项目若要求其他版本，需单独处理。 |
| TLC | [TLA+ Tools 1.7.4](https://github.com/tlaplus/tlaplus/releases/tag/v1.7.4) | 安装 `tla2tools.jar`，复用现有 Java 11 或更高版本。 |

[工具安装模块](../scripts/toolchain.py) 在临时目录下载、核对长度和 SHA-256、检查压缩包路径和解压大小，再运行版本及帮助命令。检测或下载失败就停止，保留原来的技能和代理。TLC 1.7.4 的 [帮助分支](https://github.com/tlaplus/tlaplus/blob/v1.7.4/tlatools/org.lamport.tlatools/src/tlc2/TLC.java) 可返回 1，校验同时要求实际帮助选项存在。

工具放在 `CODEX_HOME\.pstack-codex\tools`，没有设置 `CODEX_HOME` 时使用 `$HOME\.codex`。私有副本与系统同名程序相互独立。重复安装会复用经过校验的私有工具。卸载会移除本套件管理的工具，其他位置的程序、Java 和 GitHub 登录状态保持不变。

只装技能和代理时可加 `-SkipTools` 或 `--skip-tools`，以后再运行默认安装命令即可补齐工具。跳过不会删除已管理的工具。安装器不会修改用户或系统 PATH。需要在当前 PowerShell 终端直接使用命令时，运行以下代码。若使用自定义目录，请将 `$root` 改为对应目录。

```powershell
$root = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
& (Join-Path $root '.pstack-codex\tools\activate.ps1')
gh --version
lean --version
lake --version
java -cp $env:TLA2TOOLS tlc2.TLC -help
```

激活只影响当前进程及子进程。已运行的桌面程序不会自动继承这些变量。`poteto-mode` 和 `statechart` 的指令包含私有工具位置。若无法运行 PowerShell 脚本，可直接使用 `gh\bin\gh.exe` 并为 Node 子进程设置 `LEAN_SYSROOT` 和 `TLA2TOOLS`，分别指向工具目录下的 `lean` 与 `tlc\tla2tools.jar`。

## 安装与恢复原件

确认要安装时运行下列命令。

```powershell
pwsh -NoProfile -File .\scripts\install.ps1
```

若遇到同名目标，默认会列出冲突并以非零状态退出，整批不写入。之前单独安装的 `architect` 属于这种情况。确认愿意替换预览列出的**全部冲突**时，先预览再执行。

```powershell
pwsh -NoProfile -File .\scripts\install.ps1 -Preview -ReplaceConflicts
pwsh -NoProfile -File .\scripts\install.ps1 -ReplaceConflicts
python -B scripts/validate.py --installed --tools
```

原件在同一 Codex 目录的 `.pstack-codex/originals/` 下。安装记录为 `.pstack-codex/installed.json`。重复安装同一版本会验证并跳过，升级时保留首次备份。`--installed` 比较已部署文件、备份和当前工程。`--tools` 额外实测私有工具的版本和启动，未安装工具时省略此参数。指定独立目录时用 `python -B scripts/validate.py --home 'D:\Sandbox\.codex'`。

## 卸载

```powershell
pwsh -NoProfile -File .\scripts\uninstall.ps1 -Preview
pwsh -NoProfile -File .\scripts\uninstall.ps1
```

卸载仅处理安装记录中的条目，并自动把备份原件放回。若已安装内容或备份被修改、增加文件或缺失，工具会停止。保留自己的修改副本，核对差异并恢复安装记录对应的内容后再重试。`-ReplaceConflicts` 不能强制覆盖已安装后的修改。没有安装记录时不会尝试猜测和删除。

若本机策略禁止执行 PowerShell 脚本，可直接调用 Python，无须修改系统执行策略。

```powershell
python -B scripts/manage.py install --preview
python -B scripts/manage.py install --replace-conflicts --preview
python -B scripts/manage.py uninstall --preview
```

删去 `--preview` 才会执行相应操作。使用 `--home` 指定自定义目录。

## 更新源码和重新生成

```powershell
python -B scripts/update.py
```

默认下载 GitHub 的 main 快照，在临时目录生成和校验，不会替换工程或安装目录。确认目标提交及变更后，用预览显示的完整 40 位小写提交号固定更新。

```powershell
python -B scripts/update.py --commit <完整提交号> --apply
python -B scripts/validate.py
```

执行前将占位符连同尖括号替换为实际提交号。离线时可传入来自可信来源的 GitHub ZIP。以下命令只重建并检查初始缓存版本。

```powershell
$revision = '21a2ea88a5d73022a8f8079f6a710399e343113b'
python -B scripts/update.py --archive ".cache/$revision.zip" --commit $revision
```

更新只替换工程内的源码快照、锁定清单、许可证、生成目录和转换报告。更新前的文件保存在 `.cache/update-backups/prior-*/`。已安装内容保持原样，需另行确认安装。不同提交可能包含新的第三方脚本，执行前应检查源码变化。ZIP 内的提交号和哈希校验用于核对内容，不提供发布者签名验证。

上游工作流程、代理规则、组件数量或许可变化时，工具会停止并要求复核对应映射。锁定版本不变时，如只修改了本地模板，请使用 `python -B scripts/convert.py` 重新生成。

## 错误恢复

普通写入异常会按相反顺序撤回已完成的移动。断电、强制结束或撤回失败时，保留 `.pstack-codex/transaction/` 或工程内的 `.cache/update-transaction/`。此时先确认相关进程已停止，再对照 `moves.jsonl` 核对每对路径的实际状态。记录在移动前写入，最后一项可能尚未执行。不要直接删除这些目录，里面可能仍有原件。

## 回归检查

### Benny 独立包

新版安装器将默认关闭的 [Benny](../automations/benny/README.md) 放在活动 Codex 用户目录的 `.pstack-codex/benny/`，按一个独立单元校验、升级和卸载。主技能列表仍有 60 项。不要在安装目录保存个人配置。首次安装如果该目录已有非托管文件，会在写入前停止。升级不会修改已经导出到其他项目的副本。

用 `python -B scripts/benny.py --repo 'D:\Example'` 预览导出，将路径换成实际仓库。只有 `--apply` 才会补充目标仓库 `.pstack/benny/` 缺失的文件。同名内容不同会停止，需先人工核对。运行 `python -B automations/benny/preview.py` 可在工程内查看虚构报告的分类和复现决策。实际启用还需要经过验证的事件触发器和外部适配器。

### 全套测试

工作流工具随 `poteto-mode` 一起安装。安装器不自动下载 Node.js。用本机 Node.js 24.15+ 在移植工程根目录运行 `python -B scripts/validate.py --workflow-tools`，可离线检查两个命令入口。个人安装升级后用 `python -B scripts/validate.py --installed --tools --workflow-tools` 同时检查安装副本、原件备份、私有工具和工作流入口。若只更新了移植工程，`--installed` 会报告当前个人安装与新包的差异。

```powershell
python -B -m unittest discover -s tests -v
node --test tests/watch-pr.test.ts
```

测试只使用临时目录模拟安装、冲突、升级和异常回滚。静态验证无法证明当前客户端已经加载技能或支持特定模型。
