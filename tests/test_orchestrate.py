from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/poteto-mode/tools"))
import orchestrate as orch
import check_plan


class ProgramTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "run.db"
        self.plan = check_plan.load(ROOT / "docs/sample-plan.md")
        orch.operate(self.db, "init", self.plan)

    def op(self, action, name="cli", actor="one", token=""):
        return orch.operate(self.db, action, name=name, actor=actor, evidence="rev-and-test", token=token)

    def test_approval_restart_and_independent_review(self):
        with self.assertRaisesRegex(ValueError, "Approval"):
            self.op("start")
        self.op("approve")
        self.op("pause")
        with self.assertRaises(ValueError):
            self.op("start")
        self.op("resume")
        key = self.op("start")["tasks"]["cli"]["attempt"]
        with self.assertRaises(ValueError):
            self.op("submit", token="stale")
        self.op("submit", token=key)
        with self.assertRaises(ValueError):
            self.op("start", "tests")
        with self.assertRaises(ValueError):
            self.op("accept", token=key)
        self.op("accept", actor="two", token=key)
        self.op("start", "tests")
        self.assertEqual(self.op("status")["tasks"]["cli"]["state"], "done")

    def test_timeout_and_limit(self):
        for index in range(3):
            self.op("approve")
            with patch.object(orch.time, "time", return_value=0):
                self.op("start")
            self.op("recover")
            if index < 2:
                self.op("retry")
        with self.assertRaises(ValueError):
            self.op("retry")

    def test_concurrency(self):
        p = self.plan
        p["tasks"][1]["depends"] = []
        data = orch.initial(p, 1)
        orch.change(data, "start", "tests", "one")
        with self.assertRaisesRegex(ValueError, "slot"):
            orch.change(data, "start", "cli", "two")
