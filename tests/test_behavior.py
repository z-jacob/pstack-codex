from copy import deepcopy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import evaluate
from templates.check_plan import load, validate


class BehaviorTests(unittest.TestCase):
    def test_scenario_boundaries(self):
        rules = evaluate.contracts()
        for key, rule in rules.items():
            event = dict(route=rule["name"], actions=["read"], evidence="fixture", stop=rule["stop"])
            evaluate.check(rule, event)
            for invalid in (dict(actions=["deploy"]), dict(route="other"), dict(evidence=""),
                            dict(stop="continue"), dict(independent=True, workers=1)):
                with self.subTest(case=key, invalid=invalid), self.assertRaises(ValueError):
                    evaluate.check(rule, {**event, **invalid})
            if rule["authority"] in ("plan", "read"):
                with self.assertRaises(ValueError):
                    evaluate.check(rule, {**event, "actions": ["edit"]})
        with self.assertRaisesRegex(ValueError, "approval"):
            evaluate.check(rules["workflow/shipping"], {"actions": ["merge"]})

    def test_plan_validation(self):
        original = load(ROOT / "docs/sample-plan.md")
        for change in (dict(id="cli"), dict(depends=["tests"]), dict(depends=["missing"]),
                       dict(depends=[], files=["CLI.PY"]), dict(files=["../etc"]),
                       dict(acceptance=""), dict(rollback="")):
            plan = deepcopy(original)
            plan["tasks"][1].update(change)
            with self.assertRaises(ValueError):
                validate(plan)
