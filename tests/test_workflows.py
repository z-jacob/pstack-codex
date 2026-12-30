"""Static and generation tests. These do not run an agent or access a forge."""
import json
from pathlib import Path
import re
import sys
import tomllib
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import convert
import workflows
import validate


class WorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files, _, _ = convert.build(ROOT)
        cls.lock = json.loads((ROOT / "upstream.lock.json").read_bytes())
        cls.mode = cls.files[workflows.MODE + "SKILL.md"].decode()

    def playbook(self, name):
        return self.files[workflows.PLAYBOOKS + name + ".md"].decode()

    def test_one_route_for_each_source(self):
        original = {p.name for p in (ROOT / "upstream/pstack" / workflows.PLAYBOOKS).glob("*.md")}
        routes = re.findall(r"^\| \[.+?\]\(playbooks/([a-z-]+\.md)\) \|", self.mode, re.M)
        self.assertCountEqual(routes, original | {"orchestrate.md"})
        self.assertEqual(len(routes), 23)
        for filename in routes:
            text = self.files[workflows.PLAYBOOKS + filename].decode()
            self.assertIn("../SKILL.md#confirmation-and-scope", text)
            self.assertRegex(text, r"(?m)^1\. ")
            self.assertRegex(text, r"(?m)^2\. ")
            self.assertNotIn("{{", text)

    def test_reachable_from_help(self):
        validate.check_routes(self.files)
        damaged = self.files.copy()
        damaged["skills/poteto-help/SKILL.md"] = b"No links here"
        with self.assertRaisesRegex(ValueError, "Unreachable"):
            validate.check_routes(damaged)

    def test_windows_notes_and_cross_skill_calls(self):
        checks = {"show-me-your-work": "Git for Windows", "statechart": "TLA2TOOLS",
                  "ketchup-video": "font file", "figure-it-out": "plan-only"}
        for name, marker in checks.items():
            self.assertIn(marker, self.files[f"skills/{name}/SKILL.md"].decode())
        for end in (b"missing $imaginary-skill", b"Use /deslop", br"# Header\n\nBody"):
            damaged = self.files.copy()
            damaged["skills/architect/SKILL.md"] += b"\n" + end
            with self.assertRaises(ValueError):
                validate.check_routes(damaged)

    def test_native_and_portable_roles_agree(self):
        self.assertEqual({p for p in self.files if p.startswith("agents/")},
                         {"agents/poteto-agent.toml", "agents/comment-sicko.toml"})
        for name in workflows.AGENTS:
            fields = tomllib.loads(self.files["agents/" + name + ".toml"].decode())
            if name == "comment-sicko":
                self.assertEqual(fields.pop("sandbox_mode"), "read-only")
            self.assertEqual(set(fields), {"name", "description", "developer_instructions"})
            self.assertEqual(fields["name"], name)
            self.assertTrue(fields["description"].strip())
            role = self.files[workflows.MODE + "references/" + name + ".md"].decode()
            rules = self.files[workflows.MODE + "worker.md"].decode()
            self.assertEqual(fields["developer_instructions"], (role + "\n" + rules).strip())
        self.assertIn(b"Do not edit", self.files["agents/comment-sicko.toml"])

    def test_unreviewed_changes_fail(self):
        lock = json.loads(json.dumps(self.lock))
        for key in ("pstack/agents/poteto-agent.md", "pstack/skills/poteto-mode/playbooks/feature.md"):
            original = lock["files"][key]["sha256"]
            lock["files"][key]["sha256"] = "changed"
            with self.assertRaisesRegex(ValueError, "Re-review"):
                workflows.check_sources(ROOT, lock)
            lock["files"][key]["sha256"] = original

    def test_duplicate_and_missing_routes_fail(self):
        all_sections = list(workflows.sections())
        for bad in (all_sections[:-1], all_sections + all_sections[:1]):
            with patch.object(workflows, "sections", return_value=iter(bad)):
                with self.assertRaisesRegex(ValueError, "duplicate playbook|Missing playbooks"):
                    workflows.render(ROOT, self.lock, {})

    def test_checkpoint_and_operation_contracts(self):
        self.assertIn("releases the next agreed unit only", self.mode)
        self.assertIn("Stop after the plan", self.playbook("multi-phase-plan"))
        self.assertIn("Never merge", self.playbook("autopilot-stack"))
        self.assertIn("Never merge", self.playbook("babysit"))
        self.assertIn("Queued is pending", self.playbook("shipping"))
        self.assertIn("Do not commit", self.playbook("pause-safely"))
        self.assertIn("non-forced", self.playbook("worktree-cleanup"))
        for path, data in self.files.items():
            if path.startswith(workflows.PLAYBOOKS):
                self.assertNotRegex(data.decode(), r"--force|rm -rf|/loop\b|git reset --hard|/tmp/|watch-pr/")

    def test_delegation_fallback_and_model_handling(self):
        guide = self.files[workflows.MODE + "references/delegation.md"].decode()
        self.assertIn("inherited settings", guide)
        self.assertIn("leave that part blocked", guide)
        self.assertIn("process independent slices sequentially", guide)
        self.assertIn("cannot satisfy required independence", guide)
        for name in ("arena", "swarm", "interrogate", "setup-pstack", "no-comments"):
            self.assertIn(b"references/delegation.md", self.files[f"skills/{name}/SKILL.md"])

    def test_guides_link_to_generated_workflows(self):
        docs = (ROOT / "docs/workflows.zh-CN.md").read_text("utf8")
        links = re.findall(r"\]\(\.\./skills/poteto-mode/playbooks/([a-z-]+)\.md\)", docs)
        self.assertCountEqual(links, [slug for slug, *_ in workflows.sections()])
        for path in ["README.md", "README.zh-CN.md", "docs/workflows.zh-CN.md", "docs/compatibility.md", convert.REPORT]:
            text = self.files[path].decode() if path in self.files else (ROOT / path).read_text("utf8")
            for url in convert.LINK.findall(text):
                if url.startswith("https://"):
                    continue
                dest = (ROOT / path).parent / url.split("#")[0]
                key = dest.resolve().relative_to(ROOT).as_posix()
                self.assertTrue(dest.exists() or key in self.files or any(
                    p.startswith(key + "/") for p in self.files), f"{path} -> {url}")


if __name__ == "__main__":
    unittest.main()
