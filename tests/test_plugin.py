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

    def test_marketplace_and_lightweight_package(self):
        package = release.plugin_files(release.contents(ROOT))
        self.assertEqual(sum(p.endswith("/SKILL.md") for p in package), 60)
        self.assertFalse(any(p.startswith(("upstream/", "agents/", "scripts/")) for p in package))
