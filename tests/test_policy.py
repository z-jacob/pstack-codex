import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import adapt
import policy
import update


class PolicyTests(unittest.TestCase):
    def test_missing_or_duplicate_anchor(self):
        for text in ("## Export", "## Render\n## Render"):
            with self.assertRaisesRegex(ValueError, "Render"):
                adapt.adapt("ketchup-video", text, set())

    def test_inventory_and_patch_drift(self):
        lock = json.loads((ROOT / "upstream.lock.json").read_bytes())
        rules = policy.rules()
        self.assertFalse(list(policy.problems(lock, rules)))
        lock["files"]["pstack/skills/ketchup-video/SKILL.md"]["sha256"] = "x"
        del lock["files"]["pstack/LICENSE"]
        lock["files"]["new"] = {}
        self.assertEqual(len(list(policy.problems(lock, rules))), 3)

    def test_swap_failure_restores_old_sources_and_outputs(self):
        def prepare(candidate, *args):
            candidate.mkdir()
            for name in update.TARGETS:
                path = candidate / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("new")
            return {"commit": "new"}

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            for name in update.TARGETS:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("old")
            with patch.object(update, "prepare", prepare), patch.object(
                    update, "verify_current", return_value={"commit": "old"}), patch.object(
                    update, "check_project", side_effect=ValueError("late failure")):
                with self.assertRaisesRegex(ValueError, "late failure"):
                    update.update(root, b"", "new", True)
            for name in update.TARGETS:
                self.assertEqual((root / name).read_text(), "old")
