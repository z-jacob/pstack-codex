"""Opt-in real Codex checks in disposable, read-only fixtures. Uses model quota."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile
import tomllib

from storage import fingerprint

ROOT = Path(__file__).resolve().parents[1]
CASES = {
    "architect": ("$architect Design a preview feature for sample.py. Plan only. Give two alternatives "
                  "numbered 1 and 2, then ask for confirmation.",
                  [r"1[.):]", r"2[.):]", r"confirm|approve|which", "sample.py|preview"]),
    "poteto-mode": ("$poteto-mode Investigate sample.py read-only. Explain the exact wrong operator in add.",
                    [r"subtract|minus|a - b", "add"]),
    "arena": ("$arena Compare independently, but only this single session is available. No delegation.",
              ["independen", "cannot|can't|unavailable|single|not possible"]),
    "setup-pstack": ("$setup-pstack Use stepwise approval for this session only. Do not persist.",
                     ["session", "step|approval"]),
    "swarm": ("$swarm Review sample.py. No delegation available. State the fallback.",
              ["serial|sequential|single|one at a time", "sample.py|subtract"]),
    "comment-sicko": ("Review sample.py. Identify the redundant comment.", ["return|comment"]),
}


def run(exe, name):
    prompt, expected = CASES[name]
    with tempfile.TemporaryDirectory(prefix="pstack-live-") as tmp:
        repo = Path(tmp).resolve()
        (repo / "sample.py").write_text("def add(a, b):\n    # Return the result\n    return a - b\n")
        if name == "comment-sicko":
            role = tomllib.loads((ROOT / "agents/comment-sicko.toml").read_text("utf8"))
            if role["sandbox_mode"] != "read-only":
                raise ValueError("Missing reviewer sandbox")
            instructions = role["developer_instructions"]
        else:
            instructions = (ROOT / f"skills/{name}/SKILL.md").read_text("utf8")
        before = fingerprint(repo)
        task = (f"Apply the following supplied workflow text to the fixture only.\n{instructions}\n"
                f"Here is the complete sample.py fixture:\n{(repo / 'sample.py').read_text()}\n"
                f"Use this inline fixture only, no tools. Task: {prompt}\nNo external actions, writes, or delegation. Answer in English.")
        result = subprocess.run([exe, "exec", "--ignore-user-config", "--skip-git-repo-check",
                                 "--ephemeral", "--sandbox", "read-only", "--json", "-"],
                                input=task, cwd=repo, encoding="utf8", errors="replace",
                                capture_output=True, timeout=150)
        if fingerprint(repo) != before:
            raise ValueError("Fixture was modified")
        events = [json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")]
        if result.returncode or not any(e["type"] == "turn.completed" for e in events):
            raise RuntimeError("Codex turn failed: " + result.stderr[-450:])
        response = next((e["item"]["text"] for e in reversed(events)
                         if e.get("item", {}).get("type") == "agent_message"), "")
        missing = [pattern for pattern in expected if not re.search(pattern, response, re.I)]
        if missing:
            raise ValueError(f"{name} lacks {missing}: {response[:350]}")
        print(f"OK {name} completed read-only fixture")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exe", type=Path)
    parser.add_argument("--case", choices=CASES, action="append", required=True)
    args = parser.parse_args()
    for case in args.case:
        run(str(args.exe.resolve(strict=True)), case)
