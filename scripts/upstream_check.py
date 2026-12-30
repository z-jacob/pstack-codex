"""Inspect a single upstream snapshot, with optional application in a CI checkout."""
import argparse
import json
from pathlib import Path
import re
import sys
from urllib.request import urlopen

import policy
import update


def compare(old, candidate):
    before, after = old["files"], candidate["files"]
    rules = policy.rules()
    errors = list(policy.problems(candidate, rules))
    if old["counts"] != candidate["counts"]:
        errors.append("Review upstream inventory counts")
    if before.get("pstack/LICENSE") != after.get("pstack/LICENSE"):
        errors.append("Review upstream license")
    if not re.fullmatch(r"\d+\.\d+\.\d+", candidate["version"]):
        errors.append("Review version format")
    changes = []
    for key in sorted(before.keys() | after.keys()):
        if before.get(key) == after.get(key):
            continue
        category = "added" if key not in before else "removed" if key not in after else "modified"
        changes.append((key, category, rules.get(key, ("unknown",))[0]))
    return changes, errors


def report(old, new, changes, errors):
    rows = ["# pstack upstream diff", "", f"Base {old['version']} ({old['commit']})",
            f"Candidate {new['version']} ({new['commit']})", "",
            f"Changed files: {len(changes)}. Review blockers: {len(errors)}.", ""]
    rows.extend("- " + error for error in errors)
    rows += ["", "| Source | Change | Policy |", "| --- | --- | --- |"]
    rows.extend(f"| {path} | {status} | {action} |" for path, status, action in changes)
    return "\n".join(rows) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--prepare-pr", action="store_true", help="Only in a disposable checkout")
    args = parser.parse_args()
    root = update.ROOT
    old = update.verify_current(root)
    if args.archive:
        with args.archive.open("rb") as stream:
            data = stream.read(update.LIMIT + 1)
    else:
        with urlopen(update.ZIP + "main", timeout=60) as response:
            data = response.read(update.LIMIT + 1)
    _, new = update.snapshot(data)
    changes, errors = compare(old, new)
    args.report.write_text(report(old, new, changes, errors), "utf8")
    print(f"{len(changes)} changes, {len(errors)} blockers, report: {args.report}")
    if errors:
        sys.exit("Manual upstream review required")
    if changes:
        update.update(root, data, new["commit"], apply=args.prepare_pr)
        if args.prepare_pr:
            path = root / ".codex-plugin/plugin.json"
            plugin = json.loads(path.read_bytes())
            version, revision = plugin["version"].rsplit("-r", 1)
            index = int(revision) + 1 if version == new["version"] else 1
            plugin["version"] = f"{new['version']}-r{index}"
            path.write_text(json.dumps(plugin, ensure_ascii=False, indent=2) + "\n", "utf8", newline="\n")
    if args.output:
        with args.output.open("a", encoding="utf8") as stream:
            print("changed=" + str(bool(changes)).lower(), file=stream)
            print("revision=" + new["commit"], file=stream)


if __name__ == "__main__":
    main()
