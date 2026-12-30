from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import manage
import release
import validate


class PluginTests(unittest.TestCase):
    def test_project_collision_and_lifecycle(self):
        with tempfile.TemporaryDirectory() as d:
            home = manage.project_home(d)
            personal = Path(d) / "user"
            (personal / "skills/how").mkdir(parents=True)
            data = {"skills/how/SKILL.md": b"test", "agents/x.toml": b"skip",
                    manage.LICENSE: (ROOT / "LICENSE").read_bytes()}
            with self.assertRaisesRegex(ValueError, "duplicates"):
                manage.project_files(data, personal)
            package = manage.project_files(data, personal, True)
            manage.run(home, package)
            validate.check_installed(home, data, project=True)
            self.assertFalse((home / "agents").exists())
            self.assertIn("Already", manage.run(home, package))
            manage.run(home)
            self.assertFalse((home / "skills/how").exists())
            self.assertTrue((personal / "skills/how").exists())

    def test_release_line_endings(self):
        mixed = b"one\r\ntwo\n"
        for name in ("scripts/activate-tools.ps1", "scripts/templates/worker.md",
                     "tests/test_toolchain.py", ".github/workflows/ci.yml", ".codexignore"):
            self.assertEqual(release.source_bytes(name, mixed), b"one\ntwo\n")
        for name in ("upstream/pstack/README.md", "LICENSE", "scripts/templates/icon.png"):
            self.assertEqual(release.source_bytes(name, mixed), mixed)

    def test_marketplace_and_lightweight_package(self):
        package = release.plugin_files(release.contents(ROOT))
        self.assertEqual(sum(p.endswith("/SKILL.md") for p in package), 60)
        self.assertFalse(any(p.startswith(("upstream/", "agents/", "scripts/")) for p in package))
