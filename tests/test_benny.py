"""Benny contract checks. No Slack, tracker, GitHub or app-control calls."""
from copy import deepcopy
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import benny
import convert
import manage
import validate

PACK = ROOT / benny.PACK


class ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evaluate = staticmethod(runpy.run_path(str(PACK / "preview.py"))["preview"])
        cls.config = yaml.safe_load((PACK / "templates/configuration.example.yaml").read_text("utf8"))
        cls.sample = json.loads((PACK / "examples/issue.json").read_bytes())

    def setUp(self):
        self.cfg = deepcopy(self.config)
        self.cfg["slack"].update(source_channel_id="CEXAMPLE", triage_identity_user_id="UEXAMPLE")
        self.event = deepcopy(self.sample)

    def decision(self):
        result = self.evaluate(self.cfg, self.event)
        self.assertEqual(result["mode"], "offline")
        self.assertEqual(result["writes"], 0)
        return result

    def test_top_level_only_and_immutable_parent(self):
        ts = self.event["trigger"].pop("message_ts")
        self.event["trigger"].update(ts=ts)
        self.assertEqual(self.decision()["suggested_marker"], "[benny:bug]")
        for field, changes in [
            ("trigger", {"source_channel_id": "COTHER"}), ("trigger", {"thread_ts": "1700000000.000012"}),
            ("trigger", {"ts": ""}), ("trigger", {"message_ts": "123.456789"}),
            ("trigger", {"ts": 123.123456}), ("trigger", {"replay": True}),
            ("trigger", {"subtype": "message_changed"}), ("trigger", {"bot_id": "B1"}),
            ("parent", {"live": False}), ("parent", {"deleted": True}),
            ("parent", {"ts": "123.456789"}), ("parent", {"channel": "COTHER"}),
            ("parent", {"permalink": ""}),
        ]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.event = deepcopy(self.sample)
                self.event[field].update(changes)
                self.decision()

    def test_config_refuses_unsafe_overrides(self):
        self.assertIs(self.cfg["automations"]["enabled"], False)
        for section, key, value in [
            ("slack", "allow_worker_slack_writes", True), ("slack", "allow_source_root_posts", True),
            ("slack", "operations_channel_id", "CEXAMPLE"), ("repository", "draft_only", False),
            ("tracker", "require_compensation_action", False), ("verdict_markers", "other", "[benny:bug]"),
        ]:
            saved = self.cfg[section][key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.cfg[section][key] = value
                self.decision()
            self.cfg[section][key] = saved

    def test_verdict_authentication_and_scope(self):
        good = self.event["verdicts"][0]
        for changes in [{"channel": "COTHER"}, {"user": "UOTHER"}, {"deleted": True},
                        {"thread_ts": "120.123456"}, {"ts": good["thread_ts"]}, {"edited": True},
                        {"ts": "1699999999.000000"},
                        {"text": "quoted [benny:bug]"}, {"text": "[benny:bug]\n[benny:performance]"},
                        {"text": "[benny:bug] tracker=missing"}, {"text": "[benny:bug]\nextra"}]:
            with self.subTest(changes=changes):
                self.event["verdicts"] = [{**good, **changes}]
                self.assertEqual(self.decision()["reproduction"], "stop-no-trusted-verdict")
        for replies in [[], [good, good]]:
            self.event["verdicts"] = replies
            self.assertEqual(self.decision()["reproduction"], "stop-no-trusted-verdict")

    def test_dedupe_and_tracker_gates(self):
        for outcome, ticket in [("none", "new-ticket-review"), ("weak", "new-ticket-review"),
                                ("possible", "no-ticket"), ("duplicate", "recurrence-review"),
                                ("already_handled", "skip-repeat")]:
            self.event["triage"]["dedupe"] = outcome
            self.assertEqual(self.decision()["ticket"], ticket)
        for flag in ("clearly_broken", "still_live", "tracker_ready", "compensation_available"):
            self.event = deepcopy(self.sample)
            self.event["triage"][flag] = False
            self.assertEqual(self.decision()["ticket"], "no-ticket")

    def test_classification_and_optional_tracker_link(self):
        for kind in ("question", "feedback", "feature", "reroute", "unclear"):
            self.event["triage"]["classification"] = kind
            self.event["verdicts"][0]["text"] = "[benny:other]"
            self.assertEqual(self.decision()["ticket"], "no-ticket")
            self.assertEqual(self.decision()["reproduction"], "stop-other")
        self.event["triage"]["classification"] = "performance"
        self.event["verdicts"][0]["text"] = "[benny:performance] tracker=https://example.invalid/123"
        self.assertEqual(self.decision()["reproduction"], "bounded-fix-review")

    def test_ownership_control_evidence_and_fix_gates(self):
        for changes, outcome in [
            ({"existing_fix": True, "claimed": True}, "verify-existing-only"),
            ({"claimed": True}, "stop-ownership"), ({"adapter_ready": False}, "blocked-control"),
            ({"feature_mapped": False}, "blocked-control"), ({"baseline_ui_passes": 1}, "needs-reproduction"),
            ({"media_confirmed": False}, "needs-reproduction"), ({"within_budget": False}, "repro-only"),
            ({"rejection_window_clear": False}, "repro-only"), ({"root_cause_proven": False}, "repro-only"),
            ({"patched_ui_passes": 2}, "needs-verification"),
            ({"patched_ui_passes": 2, "after_evidence": True, "checks_passed": True,
              "blast_radius_clear": True, "diff_reviewed": True, "no_secrets": True}, "draft-review-only"),
        ]:
            with self.subTest(changes=changes):
                self.event = deepcopy(self.sample)
                self.event["repro"].update(changes)
                self.assertEqual(self.decision()["reproduction"], outcome)


class PackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files, _, _ = convert.build(ROOT)

    def test_three_private_roles_and_review_guard(self):
        roles = {name.split("/")[-2] for name in self.files
                 if name.startswith(benny.PACK + "/") and name.endswith("/SKILL.md")}
        self.assertEqual(roles, set(benny.ROLES))
        self.assertTrue(all(f"skills/{role}/SKILL.md" not in self.files for role in roles))
        lock = json.loads((ROOT / "upstream.lock.json").read_bytes())
        lock["files"][benny.SOURCE + "FOR_AGENTS.md"]["sha256"] = "changed"
        with self.assertRaisesRegex(ValueError, "Re-review"):
            benny.sources(ROOT, lock)

    def test_export_preserves_local_edits_and_config(self):
        with TemporaryDirectory(prefix="project with spaces ") as tmp:
            root = Path(tmp).resolve()
            (root / ".git").mkdir()
            target = root / benny.DEST
            benny.export(root, self.files)
            self.assertFalse(target.exists())
            config = root / ".pstack/config/configuration.yaml"
            config.parent.mkdir(parents=True)
            config.write_bytes(b"local")
            benny.export(root, self.files, True)
            (target / "custom.txt").write_text("mine")
            self.assertIn("0 new files", benny.export(root, self.files, True))
            (target / "README.md").write_bytes(b"keep")
            (target / "FOR_AGENTS.md").unlink()
            with self.assertRaisesRegex(ValueError, "Conflict"):
                benny.export(root, self.files, True)
            self.assertFalse((target / "FOR_AGENTS.md").exists())
            self.assertEqual((target / "README.md").read_bytes(), b"keep")
            self.assertEqual(config.read_bytes(), b"local")
            self.assertEqual((target / "custom.txt").read_text(), "mine")

    def test_install_from_previous_release_run_and_uninstall(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            package = manage.install_files(ROOT, self.files)
            old = {k: v for k, v in package.items() if not k.startswith(manage.BENNY + "/")}
            manage.run(home, old)
            manage.run(home, package)
            validate.check_installed(home, self.files)
            script = home / manage.BENNY / "preview.py"
            raw = subprocess.check_output([sys.executable, "-B", str(script)], cwd=home)
            self.assertEqual(json.loads(raw)["writes"], 0)
            self.assertEqual(len(list((home / "skills").glob("*/SKILL.md"))), 60)
            manage.run(home)
            self.assertFalse(script.exists())
