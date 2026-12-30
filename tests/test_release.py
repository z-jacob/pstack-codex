"""Checks for the release inventory and opt-in settings. No user configuration writes."""
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import convert

MODE = ROOT / "skills/poteto-mode"


class Coverage(unittest.TestCase):
    def test_scenario_inventories(self):
        cases = (("skill", (ROOT / "skills").glob("*/SKILL.md"), 60),
                 ("workflow", (MODE / "playbooks").glob("*.md"), 23))
        for kind, paths, count in cases:
            with Path(__file__).with_name(kind + "-cases.tsv").open(encoding="utf8") as stream:
                scenarios = list(csv.reader(stream, delimiter="\t"))[1:]
            self.assertEqual(len(scenarios), count)
            self.assertCountEqual([p.parent.name if kind == "skill" else p.stem for p in paths],
                                  [r[0] for r in scenarios])
            self.assertTrue(all(len(row) == 3 and all(row) for row in scenarios))

    def test_guides_and_host_boundaries(self):
        for guide in ("prompting", "recipes", "guide"):
            self.assertTrue((ROOT / "skills/poteto-help/references" / (guide + ".md")).is_file())
        text = (MODE / "references/bugbot-triage.md").read_text("utf8")
        self.assertIn("Do not post or resolve", text)
        self.assertIn("Contract-test drift", text)
        self.assertNotIn("and resolve the thread", text)
        self.assertIn("TypeScript guidance", (MODE / "SKILL.md").read_text("utf8"))
        self.assertEqual((MODE / "assets/logo.png").read_bytes(),
                         (ROOT / "upstream/pstack/assets/logo.png").read_bytes())

    def test_review_findings(self):
        checks = {
            "correct": "only if authorized", "blast-radius": "separate permission",
            "show-me-your-work": "exact command", "no-prose": "leave the blind result pending",
            "benchmark-checklist": "Win32_Processor", "maintain-verification-skill": "explicit permission",
            "principle-guard-the-context-window": "line range",
            "principle-exhaust-the-design-space": "two or three distinct prototypes",
            "principle-migrate-callers-then-delete-legacy-apis": "migrate every internal caller",
        }
        for skill, marker in checks.items():
            self.assertIn(marker, (ROOT / "skills" / skill / "SKILL.md").read_text("utf8"), skill)

    @unittest.skipUnless(__import__("shutil").which("node"), "requires Node.js")
    def test_button_simulator(self):
        html = (ROOT / "skills/make-bot-ui/tools/mock.html").read_text("utf8")
        self.assertIn("default-src 'none'", html)
        script = html.split("<script>")[1].split("</script>")[0]
        test = """
const assert = require('node:assert/strict');
const fields = {ticket:{value:'DEMO-42'}, mode:{value:'ok'}, out:{}, run:{addEventListener(){}}};
const document = {getElementById: id => fields[id]};
""" + script + """
assert.match(fields.out.textContent, /200/);
fields.mode.value='timeout'; preview(); assert.match(fields.out.textContent, /超时/);
fields.mode.value='error'; preview(); assert.match(fields.out.textContent, /503/);
fields.ticket.value='bad'; preview(); assert.match(fields.out.textContent, /编号格式/);
"""
        subprocess.run(["node", "-e", test], check=True, timeout=10)

    def test_slash_skill_does_not_rewrite_links_or_file_extensions(self):
        line = "[x](/arena) /arena.md /arena? /arena."
        self.assertEqual(convert.command_pattern({"arena"}).sub(r"$\1", line),
                         "[x](/arena) /arena.md $arena? $arena.")


class Preferences(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="home with space ")
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.path = self.home / ".pstack-codex/preferences.json"
        self.host = self.home / "config.toml"
        self.host.write_bytes(b"untouched")

    def run_helper(self, *args, ok=True):
        env = dict(os.environ, CODEX_HOME=str(self.home), PYTHONIOENCODING="gbk")
        cmd = [sys.executable, "-B", str(MODE / "tools/preferences.py"), *args]
        result = subprocess.run(cmd, env=env, capture_output=True, timeout=10)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertNotEqual(result.returncode, 0)

    def test_persistence_resolution_and_reset(self):
        defaults = self.run_helper("show")
        self.assertFalse(self.path.exists())
        self.run_helper("set", "--approval", "step", "--model", "feature=local-test",
                        "--parallelism", "3", "--independent-review")
        self.assertEqual(self.run_helper("show")["approval"], "step")
        result = self.run_helper("resolve", "--role", "feature", "--slots", "2")
        self.assertEqual(result["selection"], "unavailable")
        self.assertEqual(result["worker_limit"], 2)
        self.assertTrue(result["independent_review"])
        actual = self.run_helper("resolve", "--role", "feature", "--available", "local-test")
        self.assertEqual(actual["selection"], "local-test")
        self.assertEqual(self.run_helper("reset"), defaults)
        self.assertFalse(self.path.exists())
        self.assertEqual(self.host.read_bytes(), b"untouched")

    def test_non_ascii_paths_and_mixed_extensions(self):
        result = self.run_helper("resolve", "--role", "bug-fix", "--slots", "0",
                                 "--path", "src/🙂.tsx", "--path", "src/样本.ts", "--path", "b.py")
        self.assertEqual(result["typescript_paths"], ["src/🙂.tsx", "src/样本.ts"])
        self.assertEqual(result["worker_limit"], 0)

    def test_project_layer(self):
        self.run_helper("set", "--approval", "step", "--model", "feature=one")
        flags = ("--project", str(self.home))
        self.run_helper(*flags, "set", "--budget", "large", "--model", "bug-fix=two")
        self.run_helper("set", "--parallelism", "2")
        merged = self.run_helper(*flags, "show")
        self.assertEqual(merged["models"], {"feature": "one", "bug-fix": "two"})
        self.assertEqual((merged["parallelism"], merged["budget"]), (2, "large"))
        self.assertEqual(self.run_helper(*flags, "reset"), self.run_helper("show"))

    def test_invalid_change_preserves_data(self):
        self.run_helper("set", "--budget", "small")
        before = self.path.read_bytes()
        self.run_helper("set", "--parallelism", "-1", ok=False)
        self.run_helper("set", "--model", "unknown=invalid", ok=False)
        self.assertEqual(self.path.read_bytes(), before)
        self.path.write_bytes(b"not json")
        self.run_helper("set", "--approval", "step", ok=False)
        self.assertEqual(self.path.read_bytes(), b"not json")
