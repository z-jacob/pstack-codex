"""Preview a GitHub snapshot or apply a pinned, validated source + package update."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import re
import sys
import tempfile
from urllib.request import urlopen
import zipfile

import convert
import policy
from storage import checked_relative, fingerprint, safe, transaction, write_files
from validate import check_project, inventory

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/cursor/plugins"
ZIP = "https://codeload.github.com/cursor/plugins/zip/"
LIMIT = 128 * 1024 * 1024
EXTRAS = {"scripts/generate-pstack-harness-trees.mjs", "scripts/check-pstack-docs.mjs"}
TARGETS = ("upstream", "upstream.lock.json", "LICENSE", *convert.TREES, convert.REPORT, policy.REPORT, convert.MANIFEST)


def snapshot(data, commit=None):
    if len(data) > LIMIT:
        raise ValueError("Archive exceeds size limit")
    files, entries, seen = {}, {}, set()
    with zipfile.ZipFile(BytesIO(data)) as archive:
        sha = archive.comment.decode("ascii")
        if not re.fullmatch("[0-9a-f]{40}", sha) or (commit and commit != sha):
            raise ValueError(f"Unexpected archive revision: {sha!r}")
        top = archive.namelist()[0].partition("/")[0] if archive.namelist() else ""
        if top not in ("plugins-main", "plugins-" + sha):
            raise ValueError("Unrecognized archive root")
        size = 0
        for entry in archive.infolist():
            if entry.is_dir():
                continue
            prefix, _, path = entry.filename.partition("/")
            if prefix != top:
                raise ValueError("Mixed archive roots")
            if not path.startswith("pstack/") and path not in EXTRAS:
                continue
            checked_relative(path)
            size += entry.file_size
            if path.casefold() in seen or size > LIMIT or len(seen) >= 10000:
                raise ValueError(f"Duplicate or excessive archive entry: {path}")
            seen.add(path.casefold())
            mode = entry.external_attr >> 16
            if mode == 0 and entry.create_system == 0:
                mode = 0o100644
            if mode not in (0o100644, 0o100755):
                raise ValueError(f"Unsupported archive file: {path}")
            content = archive.read(entry)
            files["upstream/" + path] = content
            entries[path] = {"sha256": convert.digest(content), "mode": format(mode, "o")}
    if not EXTRAS <= entries.keys():
        raise ValueError("Missing upstream reference scripts")
    pkg = json.loads(files["upstream/pstack/plugin.json"])
    license_data = files["upstream/pstack/LICENSE"]
    if pkg["name"] != "pstack" or pkg["license"] != "MIT" or not license_data.startswith(b"MIT License"):
        raise ValueError("Review changed package identity or license")
    patterns = {
        "skills": "pstack/skills/[^/]+/SKILL[.]md",
        "playbooks": "pstack/skills/poteto-mode/playbooks/[^/]+[.]md",
        "agents": "pstack/agents/[^/]+[.]md",
        "automation_skills": "pstack/automations/.+/SKILL[.]md",
    }
    counts = {key: sum(bool(re.fullmatch(pattern, p)) for p in entries) for key, pattern in patterns.items()}
    lock = {"repository": REPO, "commit": sha, "version": pkg["version"],
            "archive_url": ZIP + sha, "archive_sha256": convert.digest(data),
            "source_root": "upstream", "counts": counts, "files": dict(sorted(entries.items()))}
    files["upstream.lock.json"] = (json.dumps(lock, indent=2) + "\n").encode()
    files["LICENSE"] = license_data
    return files, lock


def verify_current(root):
    # Compare to the prior file manifests, allowing a maintainer to update templates first.
    lock = json.loads(safe(root, "upstream.lock.json").read_bytes())
    old = json.loads(safe(root, convert.MANIFEST).read_bytes())
    if old["source"] != lock["commit"]:
        raise ValueError("Source and output revisions disagree")
    if inventory(root / "upstream") != {k: v["sha256"] for k, v in lock["files"].items()}:
        raise ValueError("Preserving modified upstream files")
    if fingerprint(safe(root, "LICENSE")) != lock["files"]["pstack/LICENSE"]["sha256"]:
        raise ValueError("Preserving modified license")
    actual = {f"{d}/{p}": h for d in convert.TREES for p, h in inventory(safe(root, d)).items()}
    actual[convert.REPORT] = fingerprint(safe(root, convert.REPORT))
    actual[policy.REPORT] = fingerprint(safe(root, policy.REPORT))
    if actual != old["files"]:
        raise ValueError("Preserving modified, missing or extra generated files")
    return lock


def prepare(candidate, data, commit, old):
    files, lock = snapshot(data, commit)
    before, after = old["files"], lock["files"]
    changes = [k for k in sorted(before.keys() | after.keys()) if before.get(k) != after.get(k)]
    print(f"{old['version']} -> {lock['version']} at {lock['commit']}. Changed source files: {len(changes)}")
    for path in changes[:20]:
        print(" ", path)
    if lock["commit"] == old["commit"] and changes:
        raise ValueError("The same revision has different source contents")
    if lock["counts"] != old["counts"]:
        raise ValueError("Upstream inventory counts changed. Review mappings before updating.")
    if after["pstack/LICENSE"] != before["pstack/LICENSE"]:
        raise ValueError("Review the changed upstream license before updating")
    write_files(candidate, files)
    output, _, _ = convert.build(candidate)
    write_files(candidate, output)
    check_project(candidate)
    return lock


def update(root, data, commit=None, apply=False):
    if apply and not commit:
        raise ValueError("Applying an update requires --commit with the exact revision")
    old = verify_current(root)
    if not apply:
        with tempfile.TemporaryDirectory(prefix="pstack-preview-") as tmp:
            prepare(Path(tmp).resolve(), data, commit, old)
        print("Preview verified. Project and installed skills unchanged.")
        return
    work = safe(root, ".cache/update-transaction")
    with transaction(work) as move:
        candidate = work / "candidate"
        lock = prepare(candidate, data, commit, old)
        if lock["commit"] == old["commit"]:
            print("Already at this source revision. No changes.")
            return
        if verify_current(root) != old:
            raise ValueError("Local snapshot changed during update")
        backup = safe(root, ".cache/update-backups")
        backup.mkdir(exist_ok=True)
        previous = Path(tempfile.mkdtemp(prefix="prior-", dir=backup))
        for name in TARGETS:
            dest = safe(root, name)
            move(dest, previous / name)
            move(candidate / name, dest)
        check_project(root)
    print(f"Updated project only. Prior files retained in {previous}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", help="Full 40-character Git commit. Preview defaults to main.")
    parser.add_argument("--archive", type=Path, help="Read a GitHub source ZIP instead of downloading")
    parser.add_argument("--apply", action="store_true", help="Update the project only, requires --commit")
    args = parser.parse_args()
    if args.commit is not None and not re.fullmatch("[0-9a-f]{40}", args.commit):
        parser.error("--commit must be a full lowercase Git SHA")
    if args.apply and not args.commit:
        parser.error("--apply requires --commit")
    if args.archive is not None:
        if args.archive.stat().st_size > LIMIT:
            parser.error("Archive too large")
        data = args.archive.read_bytes()
    else:
        with urlopen(ZIP + (args.commit or "main"), timeout=45) as response:
            data = response.read(LIMIT + 1)
    update(ROOT, data, args.commit, args.apply)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, RuntimeError, zipfile.BadZipFile) as error:
        sys.exit(f"Update stopped: {error}")
