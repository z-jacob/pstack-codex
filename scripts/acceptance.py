"""Run offline release gates and exercise both distributions outside the project."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import release

ROOT = release.ROOT


def run(*args, cwd=ROOT, env=None):
    print(">", *args, flush=True)
    subprocess.run(args, cwd=cwd, env=env, check=True, timeout=600)


def packages():
    digests = {}
    for suffix in ("", "-plugin"):
        path = ROOT / "dist" / (release.LABEL + suffix + ".zip")
        digest = sha256(path.read_bytes()).hexdigest()
        if path.with_suffix(".zip.sha256").read_text().strip() != digest + "  " + path.name:
            raise ValueError(f"Invalid checksum: {path.name}")
        digests[suffix] = digest
    return digests


def smoke_zip():
    with tempfile.TemporaryDirectory(prefix="pstack verify ") as tmp:
        base = Path(tmp).resolve()
        source = base / release.LABEL
        with zipfile.ZipFile(ROOT / "dist" / (release.LABEL + ".zip")) as archive:
            archive.extractall(base)
        env = dict(os.environ, CODEX_HOME=str(base / "isolated"), PYTHONUTF8="1")
        def helper(*args):
            run(sys.executable, "-B", *args, cwd=source, env=env)
        helper("scripts/manage.py", "install", "--preview", "--skip-tools")
        helper("scripts/manage.py", "install", "--skip-tools")
        helper("scripts/validate.py", "--installed", "--workflow-tools")
        helper("automations/benny/preview.py")
        helper("scripts/manage.py", "uninstall")
        if (base / "isolated/skills/poteto-mode").exists():
            raise ValueError("Incomplete uninstall")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex", type=Path, help="Also test native CLI with local marketplace and sandbox")
    args = parser.parse_args()
    py = [sys.executable, "-B"]
    run(*py, "scripts/convert.py", "--check")
    run(*py, "scripts/validate.py", "--workflow-tools")
    run(*py, "scripts/evaluate.py")
    run(*py, "scripts/check_plan.py", "docs/sample-plan.md")
    run(*py, "-m", "unittest", "discover", "-s", "tests")
    run("node", "--test", "skills/statechart/scripts/test/messages.test.ts",
        "skills/statechart/scripts/test/lean-steps.test.ts")
    release.build()
    first = packages()
    release.build()
    if first != packages():
        raise ValueError("ZIPs are not reproducible")
    smoke_zip()
    if args.codex:
        for script in ("probe_codex", "smoke_plugin", "check_sandbox"):
            run(*py, f"scripts/{script}.py", str(args.codex.resolve(strict=True)))
    print("OK release acceptance", flush=True)


if __name__ == "__main__":
    main()
