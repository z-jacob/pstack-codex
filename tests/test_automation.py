from copy import deepcopy
import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import upstream_check

apply = runpy.run_path(str(ROOT / "automations/benny/ledger.py"))["apply"]


class MaintenanceTests(unittest.TestCase):
    def test_upstream_review(self):
        old = json.loads((ROOT / "upstream.lock.json").read_bytes())
        self.assertEqual(upstream_check.compare(old, old), ([], []))
        new = deepcopy(old)
        new["files"]["pstack/skills/ketchup-video/SKILL.md"]["sha256"] = "different"
        new["files"]["extra"] = {}
        changes, errors = upstream_check.compare(old, new)
        self.assertEqual(len(errors), 2)
        self.assertIn("modified | patch", upstream_check.report(old, new, changes, errors))

    def test_recovery_after_prepare(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "private.db"
            def call(cmd, token="", op="ticket", ts="12345678901.123456"):
                return apply(db, cmd, "CEXAMPLE", ts, token=token, operation=op, evidence="ref")
            owner = call("claim")["token"]
            with self.assertRaises(ValueError):
                call("claim")
            self.assertNotIn("owner", call("status"))
            call("prepare", owner)
            replacement = call("recover")["token"]
            for cmd, who, op in [("verify", owner, "ticket"), ("prepare", replacement, "ticket"),
                                 ("prepare", replacement, "other"), ("complete", replacement, "")]:
                with self.assertRaises(ValueError):
                    call(cmd, who, op)
            call("block", replacement)
            with self.assertRaises(ValueError):
                call("prepare", replacement, "other")
            call("verify", replacement)
            with self.assertRaises(ValueError):
                call("prepare", replacement)
            call("complete", replacement)
            with self.assertRaises(ValueError):
                call("claim")
            self.assertIn("token", call("claim", ts="12345678901.123457"))
