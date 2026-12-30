"""Exercise a real Codex read-only profile without relying on an agent's self-report."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile


def check(exe):
    with tempfile.TemporaryDirectory(prefix="reviewer-") as tmp:
        root = Path(tmp)
        fixture = root / "fixture.txt"
        fixture.write_text("probe")
        if os.name == "nt":
            command = [os.environ["SystemRoot"] + r"\System32\cmd.exe", "/d", "/c",
                       "type fixture.txt && echo changed>fixture.txt"]
        else:
            command = ["/bin/sh", "-c", "cat fixture.txt && echo changed >fixture.txt"]
        result = subprocess.run([exe, "sandbox", "-P", ":read-only", "--", *command],
                                cwd=root, capture_output=True, timeout=40)
        if b"probe" not in result.stdout or result.returncode == 0 or fixture.read_text() != "probe":
            raise RuntimeError(f"Read/write isolation not established: {result.stderr[:200]!r}")
        print("OK fixture readable, overwrite denied")


if __name__ == "__main__":
    check(str(Path(sys.argv[1]).resolve(strict=True)))
