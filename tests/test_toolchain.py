"""No downloads, executable installs, profile changes or GitHub sign-in."""
import hashlib
import io
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import manage
import storage
import toolchain
import validate


class Response(io.BytesIO):
    def geturl(self):
        return "https://example.invalid/fixture"


class ToolTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.home = self.base / "temp home"
        self.package = {"skills/architect/SKILL.md": b"skill",
                        "agents/poteto-agent.toml": b"role",
                        manage.LICENSE: (ROOT / "LICENSE").read_bytes()}
        self.tools = self.home / toolchain.TOOLS

    def test_pins_match_upstream(self):
        assets = {a.name: a for a in toolchain.ASSETS}
        self.assertEqual(set(assets), {"gh", "tlc", "lean"})
        scripts = ROOT / "skills/statechart/scripts"
        tlc = (scripts / "run.ts").read_text("utf8")
        self.assertIn(assets["tlc"].url, tlc)
        self.assertIn(assets["tlc"].sha256, tlc)
        self.assertIn('"' + "v" + assets["lean"].version + '"', (scripts / "lean/ir.ts").read_text("utf8"))
        for asset in toolchain.ASSETS:
            self.assertRegex(asset.sha256, "^[a-f0-9]{64}$")
            self.assertTrue(asset.url.startswith("https://github.com/"))

    def test_install_command_defaults_to_tools(self):
        for flags, wanted in (([], True), (["--skip-tools"], False)):
            argv = ["manage.py", "install", "--home", str(self.home), "--preview", *flags]
            with patch.object(sys, "argv", argv), patch.object(manage, "payload", return_value=self.package), \
                    patch.object(manage, "run", return_value="preview") as run:
                manage.main()
                self.assertEqual(run.call_args.kwargs["tools"], wanted)

    def test_preview_and_conflict_precede_fetch(self):
        with patch.object(toolchain, "provision") as fetch:
            msg = manage.run(self.home, self.package, tools=True, preview=True)
            for item in ("gh 2.", "lean 4.", "tlc 1.", "GB free"):
                self.assertIn(item, msg)
            self.assertFalse(self.home.exists())
            storage.write_files(self.home, {"skills/architect/SKILL.md": b"user"})
            with self.assertRaisesRegex(ValueError, "Conflicts"):
                manage.run(self.home, self.package, tools=True)
            fetch.assert_not_called()

    def test_tool_upgrade_reuse_and_uninstall(self):
        def fixture(path):
            storage.write_files(path, {"gh/bin/gh.exe": b"mock", "lean/bin/lean.exe": b"mock",
                                       "tlc/tla2tools.jar": b"mock"})
        storage.write_files(self.home, {"skills/architect/SKILL.md": b"original"})
        manage.run(self.home, self.package, replace=True)
        with patch.object(toolchain, "provision", side_effect=fixture) as provision, \
                patch.object(toolchain, "check_tools") as verify:
            manage.run(self.home, self.package, tools=True)
            validate.check_installed(self.home, self.package)
            manage.run(self.home, self.package, tools=True)
            manage.run(self.home, self.package, tools=False)
            provision.assert_called_once()
            verify.assert_called_once()
        self.assertTrue((self.tools / "tlc/tla2tools.jar").exists())
        manage.run(self.home)
        self.assertFalse(self.tools.exists())
        self.assertEqual((self.home / "skills/architect/SKILL.md").read_bytes(), b"original")

    def test_download_failure_does_not_replace_conflicts(self):
        storage.write_files(self.home, {"skills/architect/SKILL.md": b"original"})
        with patch.object(toolchain, "provision", side_effect=OSError("network failure")):
            with self.assertRaisesRegex(OSError, "network failure"):
                manage.run(self.home, self.package, replace=True, tools=True)
        self.assertEqual((self.home / "skills/architect/SKILL.md").read_bytes(), b"original")
        for name in (manage.RECEIPT, "agents", toolchain.TOOLS, ".pstack-codex/transaction"):
            self.assertFalse((self.home / name).exists())

    def test_foreign_tools_protected(self):
        storage.write_files(self.tools, {"user-file": b"original"})
        with self.assertRaisesRegex(ValueError, "Existing management data"):
            manage.run(self.home, self.package, replace=True, tools=True)
        self.assertEqual((self.tools / "user-file").read_bytes(), b"original")

    def test_digest_and_size(self):
        asset = toolchain.Asset("demo", "1", "https://example.invalid/a",
                                hashlib.sha256(b"abc").hexdigest(), 3, 3)
        with patch.object(toolchain, "urlopen", return_value=Response(b"abc")):
            toolchain.download(asset, self.base / "valid")
        for i, content in enumerate((b"xyz", b"ab", b"abcd")):
            with patch.object(toolchain, "urlopen", return_value=Response(content)):
                with self.assertRaises(ValueError):
                    toolchain.download(asset, self.base / f"invalid{i}")

    def test_unzip_strips_root_and_rejects_escapes(self):
        asset = toolchain.Asset("lean", "1", "", "", 0, 3, "root/")
        archive = self.base / "fixture.zip"
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("root/bin/lean.exe", b"abc")
        toolchain.unpack(asset, archive, self.base / "lean")
        self.assertEqual((self.base / "lean/bin/lean.exe").read_bytes(), b"abc")
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("root/../escape", b"abc")
        with self.assertRaises(ValueError):
            toolchain.unpack(asset, archive, self.base / "bad")
        self.assertFalse((self.base / "escape").exists())

    def test_tlc_usage_distinguished_from_startup_error(self):
        def reply(code, text):
            return subprocess.CompletedProcess([], code, stdout=text, stderr="")
        for usage in ("TLC -workers -config", "Error: Could not load main class tlc2.TLC"):
            responses = [reply(0, "gh version 2.108.0"), reply(0, "Lean (version 4.34.1, Windows)"),
                         reply(0, "Lake version 5.0"), reply(1, usage)]
            with patch.object(toolchain, "java_runtime", return_value="java"), \
                    patch.object(subprocess, "run", side_effect=responses):
                if usage.startswith("TLC"):
                    toolchain.check_tools(self.base)
                else:
                    with self.assertRaisesRegex(ValueError, "Unexpected TLC"):
                        toolchain.check_tools(self.base)


if __name__ == "__main__":
    unittest.main()
