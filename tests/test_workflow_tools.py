"""Run the shipped tools in isolated repositories and a throwaway Codex home."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = Path("skills/poteto-mode/tools")
sys.path.insert(0, str(ROOT / "scripts"))
import convert
import manage
import validate
import workflows


class SourceTests(unittest.TestCase):
    def test_watcher_source_review_and_byte_identity(self):
        lock = json.loads((ROOT / "upstream.lock.json").read_bytes())
        for name in ["types.ts", "policy.ts", "render.ts"]:
            source = workflows.SOURCE_TOOLS + "watch-pr/" + name
            self.assertEqual((ROOT / TOOLS / name).read_bytes(), (ROOT / "upstream" / source).read_bytes())
        lock["files"][source]["sha256"] = "changed"
        with self.assertRaisesRegex(ValueError, "Re-review"):
            workflows.check_sources(ROOT, lock)


@unittest.skipUnless(shutil.which("node"), "requires Node.js 24.15+")
class ToolTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(prefix="pstack test ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.env = dict(os.environ, CODEX_HOME=str(self.root / "codex home"),
                        GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"):
            self.env.pop(key, None)

    def run_cmd(self, *args, expected=0):
        result = subprocess.run(args, capture_output=True, encoding="utf8", cwd=self.root,
                                env=self.env, timeout=35)
        self.assertEqual(result.returncode, expected, result.stderr + result.stdout)
        return result.stdout

    def test_watcher(self):
        self.run_cmd("node", "--test", ROOT / "tests/watch-pr.test.ts")
        self.run_cmd("node", ROOT / TOOLS / "watch-pr.ts", "--stack", "--queued-stack", expected=64)

    def fake_github(self):
        private = Path(self.env["CODEX_HOME"]) / ".pstack-codex/tools/gh/bin/gh.exe"
        private.parent.mkdir(parents=True)
        private.touch()
        self.env["EXPECTED_GH"] = str(private) if os.name == "nt" else "gh"
        preload = self.root / "offline.mjs"
        preload.write_text("""
import cp from 'node:child_process';
import { syncBuiltinESMExports } from 'node:module';
import { EventEmitter } from 'node:events';
import { PassThrough } from 'node:stream';
import assert from 'node:assert/strict';
const spawnSync = cp.spawnSync;
cp.spawnSync = (cmd, args, opts) => {
  if (cmd === 'git') return spawnSync(cmd, args, opts);
  assert.equal(cmd, process.env.EXPECTED_GH);
  assert.deepEqual(args.slice(0, 2), ['pr', 'list']);
  return {status: 0, stdout: JSON.stringify([
    {number: 42, headRefName:'topic', state:'OPEN', isDraft:false, isCrossRepository:false}
  ])};
};
cp.spawn = (cmd, args, opts) => {
  assert.equal(cmd, process.env.EXPECTED_GH);
  assert.equal(opts.env.GH_PROMPT_DISABLED, '1');
  assert.deepEqual(args.slice(0, 5), ['pr', 'view', '42', '--repo', 'org/demo']);
  const child = new EventEmitter();
  child.stdout = new PassThrough();
  child.stderr = new PassThrough();
  setImmediate(() => {
    child.stdout.end(JSON.stringify({mergeable:'MERGEABLE', mergeStateStatus:'CLEAN',
      reviewDecision:'APPROVED',headRefOid:'abc',headRefName:'topic',baseRefName:'main',
      state:'MERGED',mergedAt:'2026-01-01T00:00:00Z',isDraft:false}));
    child.emit('close', 0);
  });
  return child;
};
syncBuiltinESMExports();
""", encoding="utf8")
        return preload.as_uri()

    def test_gh_command_path_and_response_without_network(self):
        out = self.run_cmd("node", "--import", self.fake_github(), ROOT / TOOLS / "watch-pr.ts",
                           "--owner", "org", "--repo", "demo", "--pr", "42", "--status-only", "--pretty")
        self.assertIn("https://github.com/org/demo/pull/42", out)
        self.assertIn("merged", out)

    def test_isolated_upgrade_validation_and_uninstall(self):
        home = Path(self.env["CODEX_HOME"])
        package = manage.payload()
        old = {name: data for name, data in package.items() if not name.startswith(workflows.TOOLS)}
        manage.run(home, old)
        manage.run(home, package)
        files, _, _ = convert.build(ROOT)
        validate.check_installed(home, files)
        validate.check_workflow_tools(home)
        self.assertIn("Already installed", manage.run(home, package))
        manage.run(home)
        self.assertFalse((home / TOOLS).exists())

    def test_git_worktrees_and_local_only_behavior(self):
        repo = self.root / "main repo"
        linked = self.root / "linked tree"
        repo.mkdir()

        def git(*args):
            return self.run_cmd("git", "-C", repo, *args)

        def audit(*args, cwd=repo):
            result = self.run_cmd("node", ROOT / TOOLS / "worktree-audit.ts", "--json", *args, cwd)
            return json.loads(result)

        git("init", "-b", "main")
        (repo / ".gitignore").write_text("ignored.txt\n")
        git("add", ".gitignore")
        identity = ("-c", "user.name=Test", "-c", "user.email=test@example.invalid")
        git(*identity, "commit", "-m", "base")
        git("worktree", "add", "-b", "topic", linked)
        initial = audit()
        self.assertEqual(initial["github"], "off")
        self.assertEqual(initial["base"]["ref"], "main")
        rows = {r["branch"]: r for r in initial["rows"]}
        self.assertEqual(rows["topic"]["bucket"], "review")
        self.assertTrue(rows["topic"]["merged"])
        self.assertGreater(rows["topic"]["bytes"], 0)
        self.assertIn("main", rows["main"]["holds"])
        self.assertIn("current", rows["main"]["holds"])
        lookup = self.run_cmd("node", "--import", self.fake_github(), ROOT / TOOLS / "worktree-audit.ts",
                              "--github", "--json", repo)
        topic = next(r for r in json.loads(lookup)["rows"] if r["branch"] == "topic")
        self.assertIn("open-pr", topic["holds"])
        self.assertEqual(topic["pr"], "#42/OPEN")
        git("-C", linked, *identity, "commit", "--allow-empty", "-m", "unmerged")
        git("worktree", "lock", linked)
        for name in ("ignored.txt", "untracked.txt", ".gitignore"):
            (linked / name).write_bytes(b"ignored.txt\n# test\n")
        before = git("worktree", "list", "--porcelain")
        index = Path(git("-C", linked, "rev-parse", "--absolute-git-dir").strip()) / "index"
        old_index = index.read_bytes()
        report = audit("-b", "main", "--no-size", cwd=linked)
        row = next(row for row in report["rows"] if row["branch"] == "topic")
        self.assertIsNone(row["bytes"])
        self.assertEqual(row["bucket"], "hold")
        self.assertTrue({"unmerged", "current", "locked", "tracked", "ignored", "untracked"} <= set(row["holds"]), row)
        self.assertEqual(before, git("worktree", "list", "--porcelain"))
        self.assertEqual(old_index, index.read_bytes())
        self.run_cmd("node", ROOT / TOOLS / "worktree-audit.ts", "-b", "missing", repo, expected=1)
        self.assertTrue((linked / "ignored.txt").is_file())


if __name__ == "__main__":
    unittest.main()
