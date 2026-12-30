"""Pinned Windows x64 tools for pstack. No system package manager or PATH edits."""
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import platform
import re
import shutil
import stat
import subprocess
from urllib.request import urlopen
import zipfile

from storage import checked_relative

TOOLS = ".pstack-codex/tools"


@dataclass(frozen=True)
class Asset:
    name: str
    version: str
    url: str
    sha256: str
    size: int
    expanded: int
    prefix: str = ""


ASSETS = (
    Asset("gh", "2.108.0",
          "https://github.com/cli/cli/releases/download/v2.108.0/gh_2.108.0_windows_amd64.zip",
          "fbf16c540c4c167fd0b55da15e52cd62ee47a36bdb54e3092583699eff301ef7",
          15420133, 42446713),
    Asset("tlc", "1.7.4",
          "https://github.com/tlaplus/tlaplus/releases/download/v1.7.4/tla2tools.jar",
          "936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88",
          2274532, 2274532),
    Asset("lean", "4.34.1",
          "https://github.com/leanprover/lean4/releases/download/v4.34.1/lean-4.34.1-windows.zip",
          "457698d4e2132243e899ff32178d7ae63c16431d09ed9ad524d859c3581992af",
          850624573, 3246240978, "lean-4.34.1-windows/"),
)
RESERVE = sum(a.expanded for a in ASSETS) + max(a.size for a in ASSETS) + 256 * 1024**2


def describe(home, installed):
    names = ", ".join(f"{a.name} {a.version}" for a in ASSETS)
    action = "Keep existing private tools" if installed else "Provision private tools"
    size = "" if installed else f"\nDownload {sum(a.size for a in ASSETS)/1e6:.1f} MB. Allow {RESERVE/1e9:.2f} GB free."
    return f"{action}: {names}\nLocation: {home / TOOLS}{size}\nJava: {java_path() or 'missing (requires 11+)'}"


def java_path():
    return shutil.which(os.environ.get("JAVA") or "java")


def command(args, cwd, accepted=(0,)):
    try:
        proc = subprocess.run(args, capture_output=True, timeout=45, cwd=cwd, text=True,
                              encoding="utf8", errors="replace")
    except subprocess.TimeoutExpired as error:
        raise ValueError(f"Tool check timed out: {args[0]}") from error
    text = (proc.stdout + "\n" + proc.stderr).strip()
    if proc.returncode not in accepted:
        raise ValueError(f"Tool check failed: {args[0]} ({proc.returncode}) {text[:240]}")
    return text


def java_runtime(cwd):
    java = java_path()
    if not java:
        raise ValueError("TLC requires Java 11+ on PATH or JAVA pointing to java.exe.")
    version = command([java, "-version"], cwd)
    match = re.search(r'version\s+"(\d+)', version)
    if not match or int(match[1]) < 11:
        raise ValueError(f"TLC requires Java 11+, found {version[:80]}")
    return java


def check_tools(root):
    java = java_runtime(root)
    gh = command([root / "gh/bin/gh.exe", "--version"], root)
    lean = command([root / "lean/bin/lean.exe", "--version"], root)
    lake = command([root / "lean/bin/lake.exe", "--version"], root)
    # TLC 1.7.4 can return 1 after printing usage. Require its actual options below.
    tlc = command([java, "-cp", root / "tlc/tla2tools.jar", "tlc2.TLC", "-help"], root, (0, 1))
    if not re.search(r"\bgh version 2\.108\.0\b", gh):
        raise ValueError("Unexpected gh version")
    if not re.search(r"\bversion 4\.34\.1\b", lean) or not re.search(r"\bLake\b", lake, re.I):
        raise ValueError("Lean 4.34.1 and Lake are required")
    if not all(token in tlc for token in ("TLC", "-workers", "-config")):
        raise ValueError("Unexpected TLC help output")
    print("OK gh 2.108.0, Lean 4.34.1, Lake, TLC help and Java. No sign-in attempted.")


def download(asset, output):
    digest = hashlib.sha256()
    size = 0
    with urlopen(asset.url, timeout=90) as response, output.open("xb") as out:
        if not response.geturl().startswith("https://"):
            raise ValueError(f"Unexpected download scheme: {asset.name}")
        while block := response.read(1024 * 1024):
            size += len(block)
            if size > asset.size:
                raise ValueError(f"Unexpected download size: {asset.name}")
            digest.update(block)
            out.write(block)
    if size != asset.size or digest.hexdigest() != asset.sha256:
        raise ValueError(f"Checksum or length mismatch: {asset.name}")


def unpack(asset, archive, dest):
    dest.mkdir()
    if asset.name == "tlc":
        archive.rename(dest / "tla2tools.jar")
        return
    with zipfile.ZipFile(archive) as package:
        total = 0
        for entry in package.infolist():
            if not entry.filename.startswith(asset.prefix):
                raise ValueError(f"Unexpected archive layout: {asset.name}")
            name = entry.filename[len(asset.prefix):]
            if entry.is_dir():
                continue
            target = dest / checked_relative(name)
            total += entry.file_size
            if stat.S_IFMT(entry.external_attr >> 16) not in (0, stat.S_IFREG) or total > asset.expanded:
                raise ValueError(f"Unsupported archive member: {name}")
            target.parent.mkdir(parents=True, exist_ok=True)
            with package.open(entry) as src, target.open("xb") as dst:
                shutil.copyfileobj(src, dst, 1024 * 1024)
        if total != asset.expanded:
            raise ValueError(f"Unexpected expanded size: {asset.name}")
    archive.unlink()


def provision(root):
    if os.name != "nt" or platform.machine().lower() not in ("amd64", "x86_64"):
        raise ValueError("Bundled tools require Windows x64. Use --skip-tools for skills only.")
    root.mkdir(parents=True)
    java_runtime(root)
    if shutil.disk_usage(root).free < RESERVE:
        raise ValueError(f"Allow {RESERVE/1e9:.2f} GB free for the toolchain.")
    for asset in ASSETS:
        print(f"Fetching and verifying {asset.name} {asset.version} ({asset.size / 1e6:.1f} MB)", flush=True)
        archive = root / (asset.name + ".download")
        download(asset, archive)
        unpack(asset, archive, root / asset.name)
    shutil.copyfile(Path(__file__).with_name("activate-tools.ps1"), root / "activate.ps1")
    check_tools(root)
