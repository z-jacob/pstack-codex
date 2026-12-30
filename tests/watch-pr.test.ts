import { test } from "node:test";
import assert from "node:assert/strict";
import { main, parseArgs } from "../skills/poteto-mode/tools/watch-pr.ts";
import { WatcherQueryError } from "../skills/poteto-mode/tools/github.ts";
import { fakeReader, pendingCheck, failedCheck } from "../upstream/pstack/skills/poteto-mode/scripts/watch-pr/fakes.test-helper.ts";

async function run(args: string[], reader = fakeReader()) {
  let now = 0, out = "", err = "";
  const code = await main(["--owner", "example", "--repo", "demo", ...args], {
    reader, clock: {
      now: () => now, observedAt: () => new Date(now * 1000).toISOString(),
      async sleep(s) { now += s; assert.ok(now <= 90, "unbounded poll"); },
    },
    stdout: text => { out += text; }, stderr: text => { err += text; },
  });
  const events = out.trim() ? out.trim().split("\n").map(line => JSON.parse(line)) : [];
  return { code, events, err, last: events.at(-1) };
}

test("option defaults, frozen queue and invalid input before any requests", async () => {
  assert.deepEqual(parseArgs([]).polling, {
    interval: 60, sweepInterval: 300, timeout: 0, maxQueryErrors: 5, allowDraft: false,
  });
  assert.deepEqual(parseArgs(["--queued-stack", "--stack-prs", "#9, 12"]).stackPrs, [9, 12]);
  const reader = fakeReader();
  for (const args of [["--stack", "--queued-stack"], ["--stack-prs", "1,2"],
    ["--queued-stack", "--stack-prs", "1,1"], ["--interval", "0"], ["--timeout", "-1"],
    ["--max-query-errors", "1.5"], ["--pr", "0"], ["--unknown"]]) {
    const result = await run(args, reader);
    assert.equal(result.code, 64);
    assert.match(result.err, /error:/);
  }
  assert.deepEqual(reader.calls, []);
});

test("single PR ready and explicit failure gates", async () => {
  const args = ["--pr", "12"];
  assert.equal((await run(args)).last.kind, "READY");
  const conflicts = fakeReader({ facts: { mergeable: "CONFLICTING" } });
  assert.equal((await run(args, conflicts)).code, 2);
  const threads = fakeReader({ threads: [{ id: "t", firstComment: null, isBugbot: false, bugbotReviewPasses: 0 }] });
  assert.equal((await run(args, threads)).code, 3);
  const failed = fakeReader({ fastPath: { kind: "checks", checks: [failedCheck()] } });
  assert.equal((await run(args, failed)).code, 4);
  const draft = fakeReader({ facts: { isDraft: true } });
  assert.equal((await run(args, draft)).code, 6);
  assert.equal((await run([...args, "--allow-draft"], draft)).code, 0);
  assert.equal((await run([...args, "--status-only"], failed)).last.kind, "STATUS");
});

test("connected stack follows base order and excludes unrelated forks", async () => {
  const reader = fakeReader({ openPullRequests: [
    { number: 8, baseRefName: "part1", headRefName: "part2", isCrossRepository: false },
    { number: 7, baseRefName: "main", headRefName: "part1", isCrossRepository: false },
    { number: 9, baseRefName: "main", headRefName: "main", isCrossRepository: true },
  ] });
  const result = await run(["--pr", "8", "--stack", "--status-only"], reader);
  assert.deepEqual(result.last.rows.map(row => row.context.number), [7, 8]);
});

test("queued stack preserves order, emits progress and waits for merged state", async () => {
  const reader = fakeReader({ facts: { state: "MERGED", mergedAt: "2026-01-01T00:00:00Z" } });
  const args = ["--queued-stack", "--stack-prs", "9,7", "--timeout", "60"];
  const result = await run(args, reader);
  assert.equal(result.events[0].kind, "QUEUE");
  assert.deepEqual(result.events[0].queue.map(pr => pr.number), [9, 7]);
  assert.equal(result.last.kind, "COMPLETE");
  assert.ok(!reader.calls.includes("openPullRequests"));
  const once = await run([...args, "--status-only"]);
  assert.equal(once.events.length, 1);
  assert.equal(once.last.kind, "STATUS");
  assert.equal((await run(args)).last.kind, "TIMEOUT");
});

test("finite poll deadline and query failure budget", async () => {
  const pending = fakeReader({ fastPath: { kind: "checks", checks: [pendingCheck()] } });
  const result = await run(["--pr", "1", "--timeout", "2", "--interval", "1"], pending);
  assert.equal(result.code, 5);
  assert.equal(result.last.kind, "TIMEOUT");
  assert.ok(result.events.some(e => e.kind === "WAITING"));
  const broken = fakeReader();
  let count = 0;
  broken.pullRequest = async () => {
    count++;
    throw new WatcherQueryError({ kind: "command-exit", retryable: true, code: 1, detail: "offline" });
  };
  assert.equal((await run(["--pr", "1", "--max-query-errors", "2", "--interval", "1"], broken)).code, 7);
  assert.equal(count, 2);
});
