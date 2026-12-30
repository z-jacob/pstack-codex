"""Build a reproducible source and installer ZIP. Never read a Codex home."""
import hashlib
import importlib.metadata
import json
from pathlib import Path
import tempfile
import zipfile

from storage import checked_relative, safe
from validate import check_project

ROOT = Path(__file__).resolve().parents[1]
LABEL = "pstack-codex-0.15.51-r1"
BASE = ("README.md", "README.zh-CN.md", "LICENSE", "requirements.txt", "upstream.lock.json",
        ".gitattributes", ".gitignore", "install.ps1")


def installer_yaml():
    """Include only pure Python modules and the original license for setup."""
    dist = importlib.metadata.distribution("PyYAML")
    if dist.version != "6.0.3":
        raise ValueError("Build with PyYAML 6.0.3")
    modules = {}
    for entry in dist.files:
        name = str(entry).replace("\\", "/")
        if name.startswith("yaml/") and name.endswith(".py"):
            modules["scripts/" + checked_relative(name)] = entry.locate().read_bytes()
        if name.endswith(".dist-info/licenses/LICENSE"):
            modules["scripts/yaml/LICENSE"] = entry.locate().read_bytes()
    if not {"scripts/yaml/LICENSE", "scripts/yaml/__init__.py"} <= set(modules):
        raise ValueError("Missing PyYAML modules or license")
    return modules


def contents(root):
    files = check_project(root)
    lock = json.loads((root / "upstream.lock.json").read_bytes())
    if lock["version"] not in LABEL:
        raise ValueError("Review release label for this source snapshot")
    names = set(BASE) | {"upstream/" + path for path in lock["files"]}
    for pattern in ("scripts/*.py", "scripts/*.ps1", "scripts/templates/**/*", "tests/test_*.py",
                    "tests/*.test.ts", "tests/*-cases.tsv", "docs/*.md"):
        names.update(p.relative_to(root).as_posix() for p in root.glob(pattern)
                     if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
    for name in names:
        files[name] = safe(root, name).read_bytes()
    files.update(installer_yaml())
    return files


def build(root=ROOT):
    files = contents(root)
    dist = safe(root, "dist")
    dist.mkdir(exist_ok=True)
    target = safe(dist, LABEL + ".zip")
    with tempfile.TemporaryDirectory(dir=dist) as tmp:
        staging = Path(tmp) / target.name
        with zipfile.ZipFile(staging, "w") as archive:
            for name, data in sorted(files.items()):
                item = zipfile.ZipInfo(LABEL + "/" + checked_relative(name))
                item.create_system = 3
                item.external_attr = 0o100644 << 16
                archive.writestr(item, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
        with zipfile.ZipFile(staging) as archive:
            if len(archive.namelist()) != len(files) or archive.testzip() is not None:
                raise ValueError("ZIP verification failed")
        checksum = hashlib.sha256(staging.read_bytes()).hexdigest()
        staging.replace(target)
        sidecar = safe(dist, target.name + ".sha256")
        sidecar.write_bytes(f"{checksum}  {target.name}\n".encode())
    print(f"{target} ({len(files)} files, {target.stat().st_size} bytes)\nSHA-256 {checksum}")


if __name__ == "__main__":
    build()
