"""Generate Benny as a dormant pack. Export only on an explicit --apply."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import yaml

from storage import safe, transaction, write_files

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = Path(__file__).with_name("templates") / "benny"
PACK = "automations/benny"
SOURCE = "pstack/" + PACK + "/"
DEST = ".pstack/benny"
ROLES = ("setup-benny", "triage-issue-reports", "reproduce-and-fix-issues")
DEPENDENCIES = ("why", "tdd", "unslop", "principle-separate-before-serializing-shared-state",
                "principle-minimize-reader-load", "principle-guard-the-context-window",
                "principle-sequence-verifiable-units", "principle-fix-root-causes", "principle-prove-it-works")


def sources(root, lock):
    reviewed = json.loads((TEMPLATES / "reviewed.json").read_bytes())
    current = {k[len(SOURCE):]: v["sha256"] for k, v in lock["files"].items() if k.startswith(SOURCE)}
    if current != reviewed or lock["counts"]["automation_skills"] != len(ROLES):
        raise ValueError("Re-review Benny automation sources before updating")
    result = {}
    for name, digest in reviewed.items():
        data = safe(root / "upstream", SOURCE + name).read_bytes()
        if sha256(data).hexdigest() != digest:
            raise ValueError(f"Modified Benny source: {name}")
        result[name] = data.decode("utf8")
    return result


def configuration(text):
    cfg = yaml.safe_load(text)
    cfg["automations"]["enabled"] = False
    cfg["slack"].pop("prefer_cursor_actions")
    cfg["routing"]["map_path"] = ".pstack/config/routing.md"
    cfg["control"].update(feature_map_path=".pstack/config/feature-map.md",
                          artifact_directory="private-temporary-directory-placeholder")
    cfg["models"] = dict.fromkeys(cfg["models"], "inherit")
    return yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False)


def adapt(name, text):
    text = text.replace(".cursor/automations/benny/", DEST + "/").replace(".cursor/benny/", ".pstack/config/")
    if name.endswith("configuration.example.yaml"):
        return configuration(text)
    if name.endswith("-automation-prompt.md"):
        title = text.splitlines()[0]
        body = text[text.index("Read and follow"):].replace("The creation intent should describe this as", "Accept only")
        body = body.replace("Otherwise paraphrase the configured values.", "Otherwise stop and report the missing configuration.")
        body = body.replace("It should include the configured repository", "Check the configured repository")
        return (title + "\n\nDraft only. Read [.pstack/benny/FOR_AGENTS.md](../FOR_AGENTS.md) first. "
                "Do not execute on unresolved placeholders or without explicit activation and authorization.\n\n" + body)
    if not name.endswith("/SKILL.md"):
        return text
    text = text.replace("disable-model-invocation: true\n", "")
    text = text.replace("Prefer configured Cursor Slack actions.", "Use only authorized Slack integrations.")
    text = text.replace("Use read-only parallel workers", "If explicitly authorized, use isolated read-only workers")
    text = text.replace("Set `SOURCE_THREAD_TS` to `trigger.thread_ts` when present. Otherwise use `trigger.ts`.",
                        "Set `SOURCE_THREAD_TS` to the normalized top-level timestamp from the entry contract.")
    header, title, body = text.split("\n\n", 2)
    return (header + "\n\n" + title + "\n\nRead the [Benny entry contract](../../FOR_AGENTS.md) before any step. "
            "All actions below require its checks and the corresponding user authorization.\n\n" + body)


def render(root, lock, output):
    upstream = sources(root, lock)
    for name in DEPENDENCIES:
        if f"skills/{name}/SKILL.md" not in output:
            raise ValueError(f"Missing Benny dependency: {name}")
    mapping = {"README.md": "README.md", "FOR_AGENTS.md": "FOR_AGENTS.md",
               "skills/setup-benny/SKILL.md": "setup.md", "preview.py": "preview.py",
               "ledger.py": "ledger.py", "examples/issue.json": "issue.json"}
    for name in sorted(set(upstream) | set(mapping)):
        text = ((TEMPLATES / mapping[name]).read_text("utf8") if name in mapping
                else adapt(name, upstream[name]))
        output[f"{PACK}/{name}"] = text.encode()
    output[PACK + "/LICENSE"] = (root / "LICENSE").read_bytes()


def export(repo, files, apply=False):
    if not repo.is_dir() or not safe(repo, ".git").exists():
        raise ValueError("Choose the root of a Git checkout")
    target = safe(repo, DEST)
    pending = {}
    for name, data in files.items():
        if not name.startswith(PACK + "/"):
            continue
        relative = name[len(PACK) + 1:]
        path = safe(target, relative)
        if not path.exists():
            pending[relative] = data
        elif not path.is_file() or path.read_bytes() != data:
            raise ValueError(f"Conflict, review the local file before export: {path}")
    if pending and apply:
        scratch = safe(repo, ".pstack/benny-transaction")
        with transaction(scratch) as move:
            move_root = scratch / "new"
            write_files(move_root, pending)
            for relative in pending:
                move(move_root / relative, safe(target, relative))
    return f"{'Exported' if apply else 'Preview'}: {len(pending)} new files in {target}. No activation."


if __name__ == "__main__":
    from validate import check_project
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        print(export(args.repo.resolve(), check_project(ROOT), args.apply))
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(str(error))
