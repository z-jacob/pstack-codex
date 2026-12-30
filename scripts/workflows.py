"""Render the reviewed Codex playbooks and native + portable worker definitions."""
from hashlib import sha256
import json
from pathlib import Path
import re
import tomllib

from adapt import TEMPLATES

MODE = "skills/poteto-mode/"
PLAYBOOKS = MODE + "playbooks/"
TOOLS = MODE + "tools/"
SOURCE_TOOLS = "pstack/" + MODE + "scripts/"
AGENTS = {
    "poteto-agent": "Handle one scoped engineering or verification task assigned by the parent.",
    "comment-sicko": "Review comments and suppressions without editing files. Return evidence for the parent.",
}


# The upstream procedures assume particular tools and side effects. Re-review on drift.
def check_sources(root, lock):
    reviewed = json.loads((TEMPLATES / "reviewed-sources.json").read_bytes())
    source_keys = {
        path for path in lock["files"]
        if path.startswith(("pstack/agents/", "pstack/" + PLAYBOOKS, SOURCE_TOOLS))
        or path.startswith("pstack/skills/poteto-help/references/")
        or path in ("pstack/assets/logo.png", "pstack/" + MODE + "worker.md",
                    "pstack/" + MODE + "references/bugbot-triage.md")
    }
    if source_keys != set(reviewed):
        raise ValueError("Review added or removed upstream workflows and roles")
    for path, expected in reviewed.items():
        file = root / "upstream" / path
        if lock["files"][path]["sha256"] != expected or sha256(file.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Re-review workflow adaptation for {path}")
    return {Path(p).stem for p in reviewed if p.startswith("pstack/" + PLAYBOOKS)}


def template(name):
    return (TEMPLATES / (name + ".md")).read_text(encoding="utf8").strip()


def sections():
    for bundle in ("playbooks", "operations"):
        text = template(bundle)
        if not text.startswith("## "):
            raise ValueError(f"Missing first heading in {bundle}")
        for block in re.split(r"(?m)^## ", text)[1:]:
            header, _, body = block.partition("\n")
            slug, title, trigger = header.split(" | ")
            if not re.fullmatch("[a-z]+(?:-[a-z]+)*", slug) or not title or not trigger:
                raise ValueError(f"Invalid route: {header}")
            if not re.search(r"^1\. ", body, re.M):
                raise ValueError(f"Missing workflow steps: {slug}")
            yield slug, title, trigger, body.strip()


def render_guides(root, output, slash):
    source = root / "upstream/pstack"
    output[MODE + "assets/logo.png"] = (source / "assets/logo.png").read_bytes()
    output[MODE + "agents/openai.yaml"] += (
        b'interface:\n  icon_small: "./assets/logo.png"\n  icon_large: "./assets/logo.png"\n'
        b'  brand_color: "#FACC15"\n')
    for name in ("prompting", "recipes"):
        key = f"skills/poteto-help/references/{name}.md"
        text = (source / key).read_text("utf8")
        text = text.replace("give `/loop` that predicate", "set an explicit iteration and time limit")
        text = text.replace("/loop until done.", "stop when checks pass or after three attempts.")
        text = text.replace("with /verify-<app>", "with the available app verification skill")
        text = text.replace('Say "im going to bed" or "im stepping away" so the agent stops asking.',
                            "State the allowed actions and when the agent must stop.")
        title, body = text.split("\n", 1)
        note = "These are examples only. Respect the current approval limits. Use only authorized context and tools."
        output[key] = (title + "\n\n" + note + "\n" + slash.sub(r"$\1", body)).encode()
    key = MODE + "references/bugbot-triage.md"
    text = (source / key).read_text("utf8")
    text = text.replace("Fix it in the lowest owning PR, then reply with the commit SHA and resolve the thread.",
                        "Identify the owning PR. If authorized, verify the fix and draft a reply with the commit SHA.")
    text = text.replace("Reply with a short reason and resolve the thread.", "Draft a short evidence-based reason.")
    text = text.replace("# Bugbot triage\n", "# Bugbot triage\n\nFollow the [review rules](review-triage.md). "
                        "Do not post or resolve a thread without explicit authorization.\n", 1)
    output[key] = text.encode()
    output[TOOLS + "orchestrate.py"] = (TEMPLATES / "orchestrate.py").read_bytes()
    output[TOOLS + "check_plan.py"] = (TEMPLATES / "check_plan.py").read_bytes()
    output[TOOLS + "preferences.py"] = (TEMPLATES / "preferences.py").read_bytes()
    output["skills/make-bot-ui/tools/mock.html"] = (TEMPLATES / "mock.html").read_bytes()
    output[MODE + "references/preferences.md"] = (template("preferences") + "\n").encode()
    output["skills/poteto-help/references/guide.md"] = (template("guide") + "\n").encode()


def render_tools(root, output):
    """Preserve the reviewed upstream engine, adapting its CLI and process boundary."""
    source = root / "upstream" / SOURCE_TOOLS / "watch-pr"
    for name in ("types.ts", "policy.ts", "render.ts"):
        output[TOOLS + name] = (source / name).read_bytes()
    for name in ("github-cli.ts", "worktree-audit.ts"):
        output[TOOLS + name] = (TEMPLATES / name).read_bytes()

    github = (source / "github.ts").read_text("utf8")
    github = 'import { githubCli, readOnlyEnv } from "./github-cli.ts";\n' + github
    github = github.replace(
        "spawn(argv[0], argv.slice(1), {",
        'spawn(argv[0] === "gh" ? githubCli() : argv[0], argv.slice(1), {\n'
        '      windowsHide: true, timeout: 60000, env: readOnlyEnv,')
    github = github.replace('child.on("error", reject);',
        'child.on("error", (error) => reject(new WatcherQueryError({\n'
        '      kind: "command-exit", retryable: true, code: 127, detail: error.message,\n'
        '    })));')
    output[TOOLS + "github.ts"] = github.encode()

    cli = (source / "cli.ts").read_text("utf8")
    imports = cli[:cli.index("import {\n  Command,")] + cli[cli.index("import {\n  GhGitHubReader,"):cli.index("export interface CliOptions")]
    runtime = cli[cli.index("export interface CliRuntime"):cli.index("  let options: CliOptions;")]
    dispatch = cli[cli.index("  const render = options.pretty"):]
    entry = (TEMPLATES / "watch-pr.ts.in").read_text("utf8")
    for key, text in (("imports", imports), ("runtime", runtime), ("dispatch", dispatch)):
        entry = entry.replace("{{" + key + "}}", text.rstrip())
    output[TOOLS + "watch-pr.ts"] = entry.encode()


def render(root, lock, output):
    expected = check_sources(root, lock)
    render_tools(root, output)
    if len(expected) != lock["counts"]["playbooks"]:
        raise ValueError("Playbook count differs from the lock")
    roles = {Path(p).stem for p in lock["files"] if p.startswith("pstack/agents/")}
    if roles != set(AGENTS) or len(roles) != lock["counts"]["agents"]:
        raise ValueError("Agent list differs from the lock")
    expected.add("orchestrate")  # Local extension, separate from the locked upstream count.
    routes = ["| Workflow | Use when the goal is to |", "| --- | --- |"]
    for slug, title, trigger, body in sections():
        if slug not in expected:
            raise ValueError(f"Unknown or duplicate playbook: {slug}")
        expected.remove(slug)
        routes.append(f"| [{title}](playbooks/{slug}.md) | {trigger} |")
        text = (f"# {title}\n\nFollow the [parent scope and checkpoints](../SKILL.md#confirmation-and-scope). "
                "Stop at any pending approval before acting.\n\n" + body + "\n")
        output[PLAYBOOKS + slug + ".md"] = text.encode()
    if expected:
        raise ValueError(f"Missing playbooks: {sorted(expected)}")
    mode = MODE + "SKILL.md"
    if output[mode].count(b"{{routes}}") != 1:
        raise ValueError("Expected one workflow index")
    output[mode] = output[mode].replace(b"{{routes}}", "\n".join(routes).encode())

    worker = template("worker")
    output[MODE + "worker.md"] = (worker + "\n").encode()
    for ref in ("delegation", "review-triage"):
        output[MODE + f"references/{ref}.md"] = (template(ref) + "\n").encode()
    for name, desc in AGENTS.items():
        brief = template(name)
        output[MODE + f"references/{name}.md"] = (brief + "\n").encode()
        instructions = brief + "\n\n" + worker
        sandbox = 'sandbox_mode = "read-only"\n' if name == "comment-sicko" else ""
        toml = (f'name = "{name}"\ndescription = {json.dumps(desc)}\n'
                f"{sandbox}developer_instructions = '''\n{instructions}'''\n")
        if tomllib.loads(toml)["developer_instructions"] != instructions:
            raise ValueError(f"Invalid native agent instructions: {name}")
        output[f"agents/{name}.toml"] = toml.encode()
