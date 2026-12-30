"""Exercise file management in throwaway homes, never the user's Codex profile."""
from pathlib import Path
from io import BytesIO
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import sys
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import manage
import storage
import update

FILES = {"skills/architect/SKILL.md": b"new", "skills/how/SKILL.md": b"second",
         "agents/poteto-agent.toml": b"role", manage.LICENSE: b"license"}


class HomeTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve() / "test home" / ".codex"

    def write(self, path, data):
        storage.write_files(self.home, {path: data})

    def test_preview_never_creates_home(self):
        manage.run(self.home, FILES, preview=True)
        self.assertFalse(self.home.exists())

    def test_conflict_backup_upgrade_and_restore(self):
        originals = {"skills/architect/SKILL.md": b"local", "skills/architect/note": b"user",
                     "agents/poteto-agent.toml": b"custom agent", "config.toml": b"untouched",
                     "skills/custom/SKILL.md": b"other"}
        storage.write_files(self.home, originals)
        with self.assertRaisesRegex(ValueError, "Conflicts"):
            manage.run(self.home, FILES)
        self.assertFalse((self.home / manage.STATE).exists())
        manage.run(self.home, FILES, replace=True)
        self.assertIn("Already installed", manage.run(self.home, FILES))
        upgraded = dict(FILES, **{"skills/architect/SKILL.md": b"newer"})
        manage.run(self.home, upgraded)
        self.assertEqual((self.home / "skills/architect/SKILL.md").read_bytes(), b"newer")
        manage.run(self.home)
        self.assertIn("Nothing installed", manage.run(self.home))
        self.assertEqual({p.relative_to(self.home).as_posix(): p.read_bytes()
                          for p in self.home.rglob("*") if p.is_file()}, originals)

    def test_user_change_blocks_uninstall_and_upgrade(self):
        manage.run(self.home, FILES)
        self.write("skills/how/personal.txt", b"keep")
        before = storage.fingerprint(self.home)
        for files in (None, FILES):
            with self.assertRaisesRegex(ValueError, "skills/how"):
                manage.run(self.home, files, replace=True)
            self.assertEqual(storage.fingerprint(self.home), before)

    def test_corrupt_backup_is_never_restored(self):
        self.write("skills/architect/SKILL.md", b"old")
        manage.run(self.home, FILES, replace=True)
        (self.home / manage.STATE / "originals/skills/architect/SKILL.md").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "originals"):
            manage.run(self.home)
        self.assertEqual((self.home / "skills/architect/SKILL.md").read_bytes(), b"new")

    def test_injected_install_failure_reverses_changes(self):
        self.write("skills/architect/SKILL.md", b"original")
        real = storage.move_new
        def fail_once(src, dst):
            if dst == self.home / "skills/how":
                raise OSError("simulated failure")
            real(src, dst)
        with patch.object(storage, "move_new", fail_once):
            with self.assertRaisesRegex(OSError, "simulated"):
                manage.run(self.home, FILES, replace=True)
        self.assertEqual((self.home / "skills/architect/SKILL.md").read_bytes(), b"original")
        self.assertFalse((self.home / "agents/poteto-agent.toml").exists())
        self.assertFalse((self.home / manage.RECEIPT).exists())
        manage.run(self.home, FILES, replace=True)
        manage.run(self.home)

    def test_partial_uninstall_restores_installation(self):
        self.write("skills/architect/SKILL.md", b"original")
        manage.run(self.home, FILES, replace=True)
        real = storage.move_new
        def fail_once(src, dst):
            if src == self.home / manage.RECEIPT:
                raise OSError("simulated uninstall failure")
            real(src, dst)
        with patch.object(storage, "move_new", fail_once):
            with self.assertRaisesRegex(OSError, "simulated"):
                manage.run(self.home)
        manage.check_state(self.home, manage.read_state(self.home))
        manage.run(self.home)
        self.assertEqual((self.home / "skills/architect/SKILL.md").read_bytes(), b"original")

    def test_receipt_cannot_point_outside_units(self):
        bad = {"schema": 1, "units": {"../config.toml": "x"}, "originals": {}}
        self.write(manage.RECEIPT, json.dumps(bad).encode())
        with self.assertRaisesRegex(ValueError, "receipt"):
            manage.run(self.home)

    def test_interruption_guard(self):
        self.write(manage.STATE + "/transaction/moves.jsonl", b"prior transaction")
        with self.assertRaisesRegex(ValueError, "Pending operation"):
            manage.run(self.home, FILES)

    def test_paths(self):
        for path in ("../escape", "/root", "x/../y", "x/C:/foo", r"x\bad", "x/NUL", "x/ab.", "x//y"):
            with self.assertRaises(ValueError, msg=path):
                storage.checked_relative(path)


class UpdateTests(unittest.TestCase):
    def test_untrusted_archive(self):
        for name in ("pstack/../../outside", "pstack/a:stream", "pstack/NUL"):
            data = BytesIO()
            with zipfile.ZipFile(data, "w") as archive:
                archive.comment = b"a" * 40
                archive.writestr("plugins-main/" + name, b"sample")
            with self.assertRaisesRegex(ValueError, "Unsafe"):
                update.snapshot(data.getvalue())
            with self.assertRaisesRegex(ValueError, "revision"):
                update.snapshot(data.getvalue(), "b" * 40)

    def test_no_unpinned_writes(self):
        with self.assertRaisesRegex(ValueError, "requires --commit"):
            update.update(ROOT, b"", apply=True)

    def test_snapshot_round_trip(self):
        lock = json.loads((ROOT / "upstream.lock.json").read_bytes())
        path = ROOT / ".cache" / (lock["commit"] + ".zip")
        if not path.is_file():
            self.skipTest("Optional source ZIP not cached")
        _, actual = update.snapshot(path.read_bytes(), lock["commit"])
        self.assertEqual(actual, lock)

    def test_local_edit_blocks_refresh(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            storage.write_files(root, {
                "upstream.lock.json": b'{"commit":"old","files":{}}',
                "docs/generated-files.json": b'{"source":"old","files":{}}',
                "upstream/pstack/new.txt": b"preserve"})
            with self.assertRaisesRegex(ValueError, "modified upstream"):
                update.verify_current(root)
            self.assertEqual((root / "upstream/pstack/new.txt").read_bytes(), b"preserve")


if __name__ == "__main__":
    unittest.main()
