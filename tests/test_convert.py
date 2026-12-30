import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import convert


class SnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output, cls.count, cls.links = convert.build(ROOT)
        cls.names = {path.split("/")[1] for path in cls.output
                     if path.startswith("skills/") and path.endswith("/SKILL.md")}

    def test_all_entries_and_policies(self):
        self.assertEqual(self.count, 60)
        self.assertEqual(len(self.names), self.count)
        for name in self.names:
            entry = f"skills/{name}/SKILL.md"
            source, _ = convert.parse_entry((ROOT / "upstream/pstack" / entry).read_text("utf8"), name)
            policy = self.output.get(f"skills/{name}/agents/openai.yaml", b"{}")
            actual = yaml.safe_load(policy).get("policy", {}).get("allow_implicit_invocation", True)
            self.assertIs(actual, not source.get("disable-model-invocation", False), name)

    def test_commands_do_not_change_paths(self):
        slash = convert.command_pattern(self.names)
        text = "`/how` /why? ../how/SKILL.md https://example.org/why /how-to /why/test"
        self.assertEqual(slash.sub(r"$\1", text), "`$how` $why? ../how/SKILL.md https://example.org/why /how-to /why/test")

    def test_broken_link(self):
        files = self.output.copy()
        files["skills/how/SKILL.md"] += b"\n[bad](../missing/SKILL.md)"
        with self.assertRaisesRegex(ValueError, "Broken link"):
            convert.validate(files, self.names)

    def test_host_specific_tool_rejected(self):
        files = self.output.copy()
        files["skills/why/SKILL.md"] += b"\nUse `AskQuestion`"
        with self.assertRaisesRegex(ValueError, "Unmapped"):
            convert.validate(files, self.names)

    def test_policy_and_scope_boundaries(self):
        mode = self.output["skills/poteto-mode/SKILL.md"].decode()
        self.assertEqual(mode.count("](../principle-"), 24)
        self.assertIn("confirmation boundary", mode)
        self.assertNotIn("Use any MCP tool", mode)
        self.assertEqual(sum("/playbooks/" in p for p in self.output), 23)
        self.assertIn(b".agents/skills/", self.output["skills/create-verification-skill/SKILL.md"])

    def test_source_mismatch(self):
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            path = "pstack/skills/why/SKILL.md"
            target = root / "upstream" / path
            target.parent.mkdir(parents=True)
            target.write_bytes(b"edited")
            with self.assertRaisesRegex(ValueError, "Upstream changed"):
                convert.read_snapshot(root, {"files": {path: {"sha256": convert.digest(b"original")}}})

    def test_rebuild_and_edit_protection(self):
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            self.assertEqual(convert.sync(root, self.output, False), len(self.output))
            fresh, _, _ = convert.build(ROOT)
            self.assertEqual(convert.sync(root, fresh, True), 0)
            self.assertEqual(convert.sync(root, fresh, False), 0)
            first = root / "skills/architect/SKILL.md"
            untouched = first.read_bytes()
            fresh["skills/architect/SKILL.md"] += b"changed"
            edited = root / "skills/why/SKILL.md"
            edited.write_bytes(b"user edits")
            with self.assertRaisesRegex(ValueError, "Local edits"):
                convert.sync(root, fresh, False)
            self.assertEqual(edited.read_bytes(), b"user edits")
            self.assertEqual(first.read_bytes(), untouched)

    def test_check_never_writes(self):
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            with self.assertRaisesRegex(ValueError, "Out of date"):
                convert.sync(root, self.output, True)
            self.assertFalse(list(root.iterdir()))

    def test_unmanaged_file_is_preserved(self):
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            target = root / "skills/architect/SKILL.md"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"pre-existing")
            with self.assertRaisesRegex(ValueError, "conflicting file"):
                convert.sync(root, self.output, False)
            self.assertEqual(target.read_bytes(), b"pre-existing")

    def test_resource_bytes_unchanged(self):
        lock = json.loads((ROOT / "upstream.lock.json").read_bytes())
        for path, data in self.output.items():
            if path.startswith("skills/") and "/scripts/" in path:
                self.assertEqual(convert.digest(data), lock["files"]["pstack/" + path]["sha256"])


if __name__ == "__main__":
    unittest.main()
