"""Read-only source, package and optional deployed-content checks."""
import argparse
import json
import posixpath
from pathlib import Path
import re
import subprocess
import sys
import tomllib

import yaml

import convert
from storage import checked_relative, fingerprint, plain, safe

ROOT = Path(__file__).resolve().parents[1]


def inventory(root):
    found = {}
    def visit(directory):
        for path in directory.iterdir():
            plain(path)
            if path.is_dir():
                visit(path)
            else:
                name = path.relative_to(root).as_posix()
                found[checked_relative(name)] = convert.digest(path.read_bytes())
    plain(root)
    visit(root)
    return found


def check_routes(files):
    """Follow the public skill index and Benny's separate entrypoint."""
    pending = ["skills/poteto-help/SKILL.md", "automations/benny/FOR_AGENTS.md"]
    seen = set()
    while pending:
        name = pending.pop()
        if name in seen or name not in files:
            continue
        seen.add(name)
        for href in convert.LINK.findall(files[name].decode()):
            target = href.partition("#")[0]
            if target.endswith(".md") and not re.match(r"^[a-z]+:", target):
                pending.append(posixpath.normpath(posixpath.join(posixpath.dirname(name), target)))
    missing = [name for name in files if (name.endswith("/SKILL.md") or "/playbooks/" in name) and name not in seen]
    if missing:
        raise ValueError(f"Unreachable from poteto-help: {missing[:5]}")
    for name, data in files.items():
        if not name.startswith(("agents/", "skills/", "automations/benny/")) or not name.endswith((".md", ".toml", ".yaml")):
            continue
        text = data.decode()
        if re.search(r"\bcursor\b|/deslop\b|\bcontrol-(ui|cli)\b|\.claude/", text, re.I):
            raise ValueError(f"Review host-specific instruction: {name}")
        if re.search(r"^#+ .*\\n\\n", text, re.M):
            raise ValueError(f"Literal newline in Markdown heading: {name}")
        for skill in re.findall(r"\$([a-z][-a-z0-9]+)", text):
            if skill not in {"skill-creator", "skill-name"} and f"skills/{skill}/SKILL.md" not in files:
                raise ValueError(f"Unresolved skill {skill} in {name}")


def check_project(root):
    lock = json.loads(safe(root, "upstream.lock.json").read_bytes())
    if not re.fullmatch("[0-9a-f]{40}", lock["commit"]):
        raise ValueError("Invalid upstream commit")
    expected = {name: entry["sha256"] for name, entry in lock["files"].items()}
    actual = inventory(root / "upstream")
    if actual != expected:
        diff = [k for k in sorted(set(actual) | set(expected)) if actual.get(k) != expected.get(k)]
        raise ValueError(f"Upstream differs from lock: {diff[:5]}")
    if fingerprint(safe(root, "LICENSE")) != expected["pstack/LICENSE"]:
        raise ValueError("License mismatch")
    meta = json.loads((root / "upstream/pstack/plugin.json").read_bytes())
    if meta.get("name") != "pstack" or meta.get("version") != lock["version"]:
        raise ValueError("Unexpected upstream identity or version")
    files, _, _ = convert.build(root)
    check_routes(files)
    convert.sync(root, files, True)
    for tree in convert.TREES:
        names = {tree + "/" + p for p in inventory(safe(root, tree))}
        unexpected = names - files.keys()
        if unexpected:
            raise ValueError(f"Unmanaged package files: {sorted(unexpected)[:5]}")
    for name, data in files.items():
        if name.endswith("/agents/openai.yaml"):
            policy = yaml.safe_load(data)
            if name == "skills/poteto-mode/agents/openai.yaml":
                ui = policy.pop("interface")
                if ui != {"icon_small": "./assets/logo.png", "icon_large": "./assets/logo.png",
                          "brand_color": "#FACC15"} or "skills/poteto-mode/assets/logo.png" not in files:
                    raise ValueError("Invalid poteto-mode interface")
            if policy != {"policy": {"allow_implicit_invocation": False}}:
                raise ValueError(f"Unexpected invocation policy: {name}")
        if name.startswith("agents/"):
            agent = tomllib.loads(data.decode())
            if name == "agents/comment-sicko.toml" and agent.get("sandbox_mode") != "read-only":
                raise ValueError("Reviewer requires read-only sandbox")
            if agent["name"] != Path(name).stem or not all(agent.get(k) for k in ("description", "developer_instructions")):
                raise ValueError(f"Invalid agent: {name}")
    return files


def check_installed(home, files, root=ROOT, project=False):
    from manage import STATE, BENNY, TOOLS, read_state, check_state, unit_names, install_files
    if safe(home, STATE + "/transaction").exists():
        raise ValueError("Incomplete installation transaction")
    state = read_state(home)
    if not state:
        raise ValueError(f"No installation receipt in {home}")
    check_state(home, state)
    package = install_files(root, files)
    if project:
        from manage import LICENSE
        package = {k: v for k, v in package.items() if k == LICENSE or k.startswith("skills/")}
    if set(state["units"]) - {TOOLS} != set(unit_names(package)):
        raise ValueError("Installed unit list differs from current package")
    for name, data in package.items():
        if (home / name).read_bytes() != data:
            raise ValueError(f"Installed content differs from current package: {name}")
    for unit in state["units"]:
        if unit.startswith("skills/") or unit == BENNY:
            expected = {k[len(unit)+1:] for k in package if k.startswith(unit + "/")}
            if set(inventory(home / unit)) != expected:
                raise ValueError(f"Installed file list differs: {unit}")


def check_workflow_tools(root):
    """Check both real entrypoints without resolving a repository or using a network."""
    tools = root / "skills/poteto-mode/tools"
    for name, marker in (("watch-pr.ts", "--queued-stack"), ("worktree-audit.ts", "--no-size")):
        try:
            result = subprocess.run(["node", str(tools / name), "--help"], capture_output=True,
                                    encoding="utf8", timeout=15)
        except (OSError, subprocess.TimeoutExpired) as error:
            raise ValueError(f"{name} requires a working Node.js 24.15+ runtime: {error}") from error
        if result.returncode or marker not in result.stdout:
            raise ValueError(f"Cannot start {name}: {result.stderr.strip()}")
    print("OK watch-pr and worktree-audit entrypoints (offline)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--installed", action="store_true", help="Also verify deployed files and original backups")
    parser.add_argument("--workflow-tools", action="store_true", help="Smoke-test the two Node CLI entrypoints offline")
    parser.add_argument("--project", help="Verify lightweight project installation")
    parser.add_argument("--home", help="Check the installation under this Codex home")
    parser.add_argument("--tools", action="store_true", help="Verify installed files and run local gh, Lean, Lake and TLC version/help checks")
    args = parser.parse_args()
    files = check_project(ROOT)
    lock = json.loads((ROOT / "upstream.lock.json").read_bytes())
    print(f"OK pstack {lock['version']} at {lock['commit']}, {len(lock['files'])} source files, {len(files)} generated files")
    print(f"OK {sum(p.startswith('skills/') and p.endswith('/SKILL.md') for p in files)} skills, "
          f"{sum(p.startswith('automations/') and p.endswith('/SKILL.md') for p in files)} dormant Benny skills, "
          f"{sum('/playbooks/' in p for p in files)} workflows, {sum(p.startswith('agents/') for p in files)} agents")
    target = ROOT
    if args.project:
        from manage import project_home
        if args.home or args.installed or args.tools:
            parser.error("Use --project alone or with --workflow-tools")
        target = project_home(args.project)
        check_installed(target, files, project=True)
        print(f"OK project skills: {target}")
    elif args.installed or args.home or args.tools:
        from manage import codex_home
        home = codex_home(args.home)
        check_installed(home, files)
        target = home
        print(f"OK installed files and backups: {home}")
        if args.tools:
            from manage import TOOLS, read_state
            from toolchain import check_tools
            if TOOLS not in read_state(home)["units"]:
                raise ValueError("No managed private toolchain in this installation")
            check_tools(home / TOOLS)
    if args.workflow_tools:
        check_workflow_tools(target)
    print("No agent was launched.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as error:
        sys.exit(f"Validation failed: {error}")
