"""Exercise the actual release ZIP in a disposable local marketplace."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

from release import LABEL, ROOT


def smoke(exe):
    with tempfile.TemporaryDirectory(prefix="pstack plugin ") as tmp:
        base = Path(tmp).resolve()
        (base / "codex").mkdir()
        env = {**os.environ, "CODEX_HOME": str(base / "codex"), "HOME": tmp, "USERPROFILE": tmp}
        label = LABEL + "-plugin"
        with zipfile.ZipFile(ROOT / "dist" / (label + ".zip")) as archive:
            archive.extractall(base)

        def plugin(*args):
            raw = subprocess.check_output([exe, "plugin", *args, "--json"], env=env,
                                          cwd=base, timeout=60)
            return json.loads(raw)

        plugin("marketplace", "add", str(base / label))
        installed = plugin("add", "pstack-codex@pstack-local")
        target = Path(installed["installedPath"])
        if not target.resolve().is_relative_to(base):
            raise ValueError("Unexpected installation scope")
        skills = list((target / "skills").glob("*/SKILL.md"))
        if len(skills) != 60 or not (target / "skills/poteto-mode/tools/watch-pr.ts").is_file():
            raise ValueError("Incomplete plugin")
        plugin("remove", "pstack-codex@pstack-local")
        if target.exists():
            raise ValueError("Plugin cache was not removed")
        plugin("marketplace", "remove", "pstack-local")
        print("OK temporary marketplace, plugin add, 60 entries, removal")


if __name__ == "__main__":
    smoke(str(Path(sys.argv[1]).resolve(strict=True)))
