"""Build a reproducible Codex skill tree from the local, locked pstack snapshot."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import posixpath
import re
from tempfile import NamedTemporaryFile

import yaml

import benny
import workflows
import policy
from adapt import DESCRIPTIONS, LIMITS, adapt

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "docs/generated-files.json"
REPORT = "docs/conversion-report.md"
TREES = ("skills", "agents", benny.PACK)
SOURCE = "pstack/skills/"
POLICY = b"policy:\n  allow_implicit_invocation: false\n"
HOST = re.compile(r"(?i)\.cursor[/\\]|cursor-team-kit|api2\.cursor|AskQuestion|subagent_type|"
                  r"generalPurpose|allow_multiple|cloud_base_branch|run_in_background|SendToUser|/loop\b|"
                  r"claude-(opus|fable)|gemini-4-|/add-plugin|\.mdc\b|agent-transcripts/|`Task`")
LINK = re.compile(r"\]\(([^)\s]+)\)")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_snapshot(root, lock):
    base = root / "upstream"
    source = {}
    for path, info in lock["files"].items():
        if not path.startswith(SOURCE):
            continue
        file = (base / path).resolve()
        if not file.is_relative_to(base / SOURCE):
            raise ValueError(f"Unexpected source path {path}")
        data = file.read_bytes()
        if digest(data) != info["sha256"]:
            raise ValueError(f"Upstream changed: {path}")
        source[path[len(SOURCE):]] = data
    return source


def parse_entry(content, name):
    match = re.fullmatch(r"---\n(.*?)\n---\n(.*)", content, re.S)
    if not match:
        raise ValueError(f"Missing frontmatter: {name}")
    meta = yaml.safe_load(match[1])
    if not isinstance(meta, dict) or meta.get("name") != name:
        raise ValueError(f"Name mismatch: {name}")
    if not re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
        raise ValueError(f"Invalid skill name: {name}")
    desc = meta.get("description")
    if not isinstance(desc, str) or not desc.strip() or len(desc) > 1024 or re.search("[<>]", desc):
        raise ValueError(f"Invalid description: {name}")
    if not match[2].strip():
        raise ValueError(f"Empty skill: {name}")
    return meta, match[2]


def command_pattern(names):
    # Match slash commands, never path components, links, options or URL segments.
    return re.compile(r"(?<!\]\()(?<![\w./:$-])/(" + "|".join(map(re.escape, sorted(names))) + r")(?![\w/-]|\.\w)")


def convert(source):
    names = {p.split("/")[0] for p in source if re.fullmatch("[^/]+/SKILL.md", p)}
    slash = command_pattern(names)
    output = {}
    for path, data in source.items():
        name, subpath = path.split("/", 1)
        if name not in names:
            raise ValueError(f"Orphan resource: {path}")
        if subpath == "SKILL.md":
            meta, body = parse_entry(data.decode("utf-8-sig"), name)
            extra = set(meta) - {"name", "description", "disable-model-invocation", "paths", "icon", "color"}
            if extra or type(meta.get("disable-model-invocation", False)) is not bool:
                raise ValueError(f"Review frontmatter: {path} {extra}")
            if "paths" in meta and (name != "typescript-best-practices" or meta["paths"] != ["**/*.ts", "**/*.tsx"]):
                raise ValueError(f"Unmapped paths: {path}")
            if meta.get("disable-model-invocation"):
                output[f"skills/{name}/agents/openai.yaml"] = POLICY
            desc = DESCRIPTIONS.get(name, meta["description"]).replace("via create-skill", "via skill-creator")
            body = adapt(name, body, names)
            text = f"---\nname: {name}\ndescription: {json.dumps(desc, ensure_ascii=False)}\n---\n\n{body}"
            data = slash.sub(r"$\1", text).encode()
        elif name in {"poteto-mode", "poteto-help"}:
            # Render reviewed guides, playbooks and command adapters after the entrypoints.
            continue
        elif subpath == "agents/openai.yaml":
            raise ValueError(f"Review upstream Codex policy: {path}")
        elif path.endswith(".md"):
            data = slash.sub(r"$\1", data.decode()).encode()
        output["skills/" + path] = data
    return output, names


def validate(output, names):
    urls = 0
    slash = command_pattern(names)
    for path, data in output.items():
        if path.endswith(".toml") and path.startswith("agents/") and HOST.search(data.decode()):
            raise ValueError(f"Host-specific fields in agent: {path}")
        if not path.endswith(".md"):
            continue
        text = data.decode()
        if path.endswith("/SKILL.md"):
            meta, _ = parse_entry(text, path.split("/")[-2])
            if set(meta) != {"name", "description"} or "{{" in text:
                raise ValueError(f"Unresolved metadata or template: {path}")
        problem = HOST.search(text) or slash.search(text)
        if problem:
            raise ValueError(f"Unmapped {problem[0]} in {path}")
        for href in LINK.findall(text):
            target, _, anchor = href.partition("#")
            if not target or re.match(r"^[a-z]+:", target):
                continue
            dest = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
            if dest not in output and not any(p.startswith(dest + "/") for p in output):
                raise ValueError(f"Broken link {path} -> {href}")
            if anchor and dest in output:
                headings = re.findall(r"^#+ (.+)$", output[dest].decode(), re.M)
                if anchor not in [h.lower().replace(" ", "-") for h in headings]:
                    raise ValueError(f"Missing heading {path} -> {href}")
            urls += 1
    mode = output["skills/poteto-mode/SKILL.md"].decode()
    help_text = output["skills/poteto-help/SKILL.md"].decode()
    for name in names:
        if name == "poteto-help":
            continue
        index = mode if name.startswith("principle-") else help_text
        if f"](../{name}/SKILL.md)" not in index:
            raise ValueError(f"Unindexed skill: {name}")
    return urls


def report(lock, output, names, links):
    explicit = {n for n in names if f"skills/{n}/agents/openai.yaml" in output}
    lines = [
        "# Codex 技能转换报告", "",
        f"基于 [pstack {lock['version']}]({lock['repository']}/tree/{lock['commit']}/pstack)，共生成 {len(names)} 个技能。",
        f"已检查 {links} 处本地 Markdown 链接。{len(explicit)} 个技能保留显式调用策略，其余沿用 Codex 默认触发方式。",
        "", "## 当前范围", "",
        "本报告记录静态转换结果。安装、客户端实际调用和外部依赖验证另行进行。",
        "poteto-mode 使用原版插件标志和黄色界面配置，具体显示取决于客户端。技能正文保留英文，使用 `$技能名` 调用。",
        f"已生成 {sum('/playbooks/' in p for p in output)} 个[工作流程](../skills/poteto-mode/SKILL.md#playbooks)和 {lock['counts']['agents']} 个[代理配置](../agents/)。详见[工作流程说明](workflows.zh-CN.md)。",
        "代理未固定模型。没有授权、没有委派工具或缺少独立环境时，明确报告缺口。顺序处理不能替代独立验收。",
        "提供 [GitHub PR 监听器](../skills/poteto-mode/tools/watch-pr.ts) 和[工作树审计工具](../skills/poteto-mode/tools/worktree-audit.ts)。按需运行，不创建定时任务。",
        "[Benny](../automations/benny/README.md) 包含 3 个独立配套技能及 2 份提示模板，默认关闭。未注册 Slack 触发器或启用外部操作。",
        "", "## 技能清单", "",
        "| 技能 | 触发方式 | 转换说明 |", "| --- | --- | --- |",
    ]
    for name in sorted(names):
        note = LIMITS.get(name, "保留原工作方法，已检查格式及链接")
        policy = "显式" if name in explicit else "默认"
        lines.append(f"| [{name}](../skills/{name}/SKILL.md) | {policy} | {note} |")
    return ("\n".join(lines) + "\n").encode()


def build(root):
    lock = json.loads((root / "upstream.lock.json").read_bytes())
    source = read_snapshot(root, lock)
    output, names = convert(source)
    if len(names) != lock["counts"]["skills"]:
        raise ValueError("Skill count does not match the snapshot")
    workflows.render(root, lock, output)
    workflows.render_guides(root, output, command_pattern(names))
    benny.render(root, lock, output)
    links = validate(output, names)
    output[policy.REPORT] = policy.coverage(lock, output)
    output[REPORT] = report(lock, output, names, links)
    manifest = {"source": lock["commit"], "files": {p: digest(data) for p, data in output.items()}}
    output[MANIFEST] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    return output, len(names), links


def sync(root, output, check):
    """Preflight all paths. Never prune a local file or overwrite an untracked edit."""
    previous = root / MANIFEST
    if previous.resolve() != previous.absolute():
        raise ValueError("Unexpected manifest path")
    old = json.loads(previous.read_bytes())["files"] if previous.exists() else {}
    obsolete = set(old) - set(output)
    if obsolete:
        raise ValueError(f"Review obsolete generated files before regenerating: {sorted(obsolete)}")
    pending = []
    for path, data in output.items():
        target = root / path
        if target.resolve() != target.absolute() or not target.is_relative_to(root):
            raise ValueError(f"Unexpected output path: {path}")
        current = target.read_bytes() if target.exists() else None
        if current == data:
            continue
        if current is not None and path != MANIFEST and digest(current) != old.get(path):
            raise ValueError(f"Local edits or conflicting file: {path}")
        pending.append((target, data))
    if check and pending:
        raise ValueError(f"Out of date: {len(pending)} files, first {pending[0][0]}")
    for target, data in pending:
        target.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=target.parent, delete=False) as tmp:
            tmp.write(data)
        os.replace(tmp.name, target)
    return len(pending)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify outputs without writing")
    args = parser.parse_args()
    files, count, links = build(ROOT)
    changed = sync(ROOT, files, args.check)
    print(f"{count} skills, {links} local links, {len(files)} files, {changed} written.")
