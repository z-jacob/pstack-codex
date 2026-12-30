"""Check skill discovery on a local Codex binary without running a model or installing."""
import argparse
import json
import os
from pathlib import Path
import queue
import shutil
import subprocess
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parents[1]


def query(exe, repo, env):
    """Keep stdin open until skills/list returns. Some clients drop requests at EOF."""
    inbox = queue.Queue()
    # A helper inherited the legacy CLI's stdout handle on Windows. Let the
    # reader own the pipe so Popen.__exit__ never waits for that helper's EOF.
    read_fd, write_fd = os.pipe()
    try:
        child = subprocess.Popen([str(exe), "app-server"], cwd=repo, env=env,
                                 stdin=subprocess.PIPE, stdout=write_fd, stderr=subprocess.DEVNULL)
    except BaseException:
        os.close(read_fd)
        raise
    finally:
        os.close(write_fd)
    with child:
        def reader():
            with os.fdopen(read_fd, "rb") as stream:
                for line in stream:
                    inbox.put(line)
            inbox.put(None)

        def send(method, params, request_id=None):
            msg = {"method": method, "params": params}
            if request_id is not None:
                msg["id"] = request_id
            child.stdin.write((json.dumps(msg) + "\n").encode())
            child.stdin.flush()

        thread = threading.Thread(target=reader, daemon=True)
        thread.start()
        try:
            send("initialize", {"clientInfo": {"name": "pstack_probe", "version": "1.0"}}, 1)
            deadline = time.monotonic() + 25
            while time.monotonic() < deadline:
                try:
                    line = inbox.get(timeout=max(0, deadline - time.monotonic()))
                except queue.Empty:
                    break
                if line is None:
                    raise RuntimeError("Codex stopped before returning the skill index")
                msg = json.loads(line)
                if msg.get("error"):
                    raise RuntimeError(str(msg["error"])[:250])
                if msg.get("id") == 1:
                    send("initialized", {})
                    send("skills/list", {"cwds": [str(repo)], "forceReload": True}, 2)
                elif msg.get("id") == 2:
                    return msg["result"]["data"][0]
            raise TimeoutError("Timed out waiting for the local skill index")
        finally:
            child.stdin.close()
            try:
                child.wait(timeout=6)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
            thread.join(timeout=1)


def probe(exe, scope):
    base = Path(tempfile.mkdtemp(prefix="pstack-probe-")).resolve()
    try:
        repo, home = base / "repo", base / "home"
        codex = home / ".codex"
        codex.mkdir(parents=True)
        (repo / ".git").mkdir(parents=True)
        target = (repo / ".agents" if scope == "repo" else codex) / "skills"
        # Only metadata files needed for discovery. No source scripts or host credentials.
        expected = {}
        for entry in (ROOT / "skills").glob("*/SKILL.md"):
            name = entry.parent.name
            dest = target / name
            dest.mkdir(parents=True)
            shutil.copyfile(entry, dest / "SKILL.md")
            policy = entry.parent / "agents/openai.yaml"
            if policy.exists():
                (dest / "agents").mkdir()
                shutil.copyfile(policy, dest / "agents/openai.yaml")
            expected[name] = (dest / "SKILL.md").resolve()
        if not expected:
            raise ValueError("No generated skills found")
        (codex / "config.toml").write_text(
            '[projects.' + json.dumps(str(repo)) + ']\ntrust_level = "trusted"\n', encoding="utf8")
        keys = {"PATH", "WINDIR", "SYSTEMROOT", "TEMP", "TMP", "COMSPEC", "PATHEXT",
                "PROGRAMFILES", "PROGRAMDATA", "PROCESSOR_ARCHITECTURE"}
        env = {k: v for k, v in os.environ.items() if k.upper() in keys}
        env.update(CODEX_HOME=str(codex), HOME=str(home), USERPROFILE=str(home),
                   LOCALAPPDATA=str(home / "local"), APPDATA=str(home / "roaming"))
        version = subprocess.check_output([str(exe), "--version"], cwd=repo, env=env, timeout=10).decode().strip()
        result = query(exe, repo, env)
        found = [s["name"] for s in result["skills"] if s.get("enabled")
                 and s["name"] in expected and Path(s["path"]).resolve() == expected[s["name"]]]
        errors = result.get("errors", [])
        print(f"{version} {scope}: {len(found)}/{len(expected)} enabled, {len(errors)} index errors", flush=True)
        if sorted(found) != sorted(expected) or errors:
            raise ValueError(f"Skill discovery mismatch: missing {sorted(expected.keys()-set(found))}, errors {errors[:2]}")
    finally:
        # A short-lived helper can keep the temporary directory open on Windows.
        for attempt in range(180):
            try:
                shutil.rmtree(base)
                break
            except OSError:
                if attempt == 179:
                    raise
                time.sleep(0.25)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path, help="Path to a trusted native Codex executable")
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--scope", choices=("repo", "user", "both"), default="both")
    options.add_argument("--installed", type=Path, metavar="PROJECT",
                         help="Check actual user skill paths as seen from PROJECT instead of creating fixtures")
    args = parser.parse_args()
    binary = args.binary.resolve(strict=True)
    if not binary.is_file() or (os.name == "nt" and binary.suffix.lower() != ".exe"):
        parser.error("Expected a native executable")
    if args.installed:
        from manage import codex_home
        repo = args.installed.resolve(strict=True)
        if not repo.is_dir():
            parser.error("Expected a project directory")
        home = codex_home()
        expected = {p.parent.name: home / "skills" / p.parent.name / p.name
                    for p in (ROOT / "skills").glob("*/SKILL.md")}
        if not expected:
            parser.error("Generated skills missing")
        result = query(binary, repo, os.environ.copy())
        found = [s for s in result["skills"] if s["name"] in expected]
        matches = [s["name"] for s in found if s["enabled"] and Path(s["path"]).resolve() == expected[s["name"]]]
        print(f"{len(matches)}/{len(expected)} installed paths enabled, "
              f"{len(found) - len(matches)} other matches, {len(result['errors'])} index errors")
        if sorted(matches) != sorted(expected) or len(found) != len(matches) or result["errors"]:
            raise SystemExit("Review skill index errors, missing entries or name conflicts")
    else:
        for profile in (("repo", "user") if args.scope == "both" else (args.scope,)):
            probe(binary, profile)
