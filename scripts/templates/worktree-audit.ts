// Local Git inventory. Never fetch, prune, remove, or read private chat history.
import { spawnSync } from "node:child_process";
import { lstatSync, readdirSync, realpathSync } from "node:fs";
import { join } from "node:path";
import { parseArgs } from "node:util";
import { githubCli, readOnlyEnv } from "./github-cli.ts";

type RecordFields = Map<string, string>;
type Pr = { number: number; state: string; headRefName: string; isDraft: boolean; isCrossRepository: boolean };

function query(cwd: string, bin: string, args: string[]) {
  const result = spawnSync(bin, args, {
    cwd, encoding: "utf8", windowsHide: true, timeout: 60_000,
    env: readOnlyEnv, maxBuffer: 32 * 1024 * 1024, stdio: ["ignore", "pipe", "pipe"],
  });
  return result.status === 0 ? result.stdout : null;
}

function git(cwd: string, ...args: string[]) {
  return query(cwd, "git", ["--no-optional-locks", ...args]);
}

function records(raw: string): RecordFields[] {
  return raw.split("\0\0").filter(Boolean).map(block => {
    const fields = new Map<string, string>();
    for (const entry of block.split("\0")) {
      const i = entry.indexOf(" ");
      fields.set(i < 0 ? entry : entry.slice(0, i), i < 0 ? "" : entry.slice(i + 1));
    }
    if (!fields.get("worktree")) throw Error("invalid git worktree record");
    return fields;
  });
}

function sizeBytes(root: string) {
  const pending = [root];
  let total = 0;
  try {
    while (pending.length) {
      const dir = pending.pop()!;
      for (const name of readdirSync(dir)) {
        if (name === ".git") continue;
        const path = join(dir, name);
        const stat = lstatSync(path);
        if (stat.isDirectory()) pending.push(path);
        else if (stat.isFile()) total += stat.size;
      }
    }
    return total;
  } catch { return null; }
}

function prs(cwd: string): Pr[] | null {
  const text = query(cwd, githubCli(), ["pr", "list", "--state", "all", "--limit", "1000",
    "--json", "number,state,headRefName,isDraft,isCrossRepository"]);
  if (text === null) return null;
  try {
    const rows = JSON.parse(text);
    if (!Array.isArray(rows) || !rows.every(p => Number.isSafeInteger(p?.number)
        && typeof p.isCrossRepository === "boolean" && typeof p.headRefName === "string"
        && typeof p.isDraft === "boolean" && ["OPEN", "CLOSED", "MERGED"].includes(p.state)))
      return null;
    return rows.filter(p => !p.isCrossRepository);
  } catch { return null; }
}

function remoteState(cwd: string, branch: string | null) {
  if (!branch) return "detached";
  const ref = "refs/remotes/origin/" + branch;
  if (git(cwd, "rev-parse", "--verify", "--quiet", ref) === null) return "no-local-ref";
  const counts = git(cwd, "rev-list", "--left-right", "--count", "HEAD..." + ref);
  if (counts === null) return "unknown";
  const [ahead, behind] = counts.trim().split(/\s+/).map(Number);
  return ahead || behind ? `ahead:${ahead},behind:${behind}` : "pushed";
}

function audit(repo: string, requested: string | undefined, github: boolean, size: boolean) {
  const raw = git(repo, "worktree", "list", "--porcelain", "-z");
  if (!raw) throw Error("cannot list Git worktrees");
  const current = git(repo, "rev-parse", "--show-toplevel")?.trimEnd();
  const refs = requested ? [requested] : ["origin/HEAD", "origin/main", "origin/master", "main", "master"];
  const base = refs.map(ref => ({
    ref, oid: git(repo, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}")?.trim(),
  })).find(b => b.oid);
  if (!base) throw Error("base not found locally, supply --base REF");
  const pulls = github ? prs(repo) : null;
  const rows = records(raw).map((fields, index) => {
    const path = fields.get("worktree")!;
    const head = fields.get("HEAD");
    const branch = fields.get("branch")?.replace(/^refs\/heads\//, "") ?? null;
    const holds: string[] = [];
    if (index === 0) holds.push("main");
    if (fields.has("locked")) holds.push("locked");
    if (fields.has("prunable")) holds.push("prunable");
    if (fields.has("bare")) holds.push("bare");
    let valid = false;
    try {
      const top = git(path, "rev-parse", "--show-toplevel")?.trimEnd();
      valid = !!head && !!top && realpathSync(top) === realpathSync(path)
        && git(path, "rev-parse", "HEAD")?.trim() === head;
      if (current && realpathSync(current) === realpathSync(path)) holds.push("current");
    } catch { valid = false; }
    if (!valid) holds.push("unavailable");
    const status = valid ? git(path, "status", "--porcelain=v1", "-z", "--no-renames",
      "--untracked-files=normal", "--ignored=matching", "--ignore-submodules=none") : null;
    const entries = status?.split("\0").filter(Boolean) ?? [];
    const dirty = new Set(entries.map(e => e.startsWith("!!") ? "ignored" :
      e.startsWith("??") ? "untracked" : "tracked"));
    if (status === null) dirty.add("unknown");
    holds.push(...dirty);
    const ancestor = head && git(repo, "merge-base", head, base.oid!)?.trim();
    const merged = ancestor ? ancestor === head : null;
    if (!merged) holds.push(merged === null ? "ancestry-unknown" : "unmerged");
    const matches = pulls?.filter(p => p.headRefName === branch) ?? [];
    const pr = matches.find(p => p.state === "OPEN") ?? matches[0];
    if (pr?.state === "OPEN") holds.push("open-pr");
    if (github && !pulls) holds.push("pr-unknown");
    const ts = head && git(repo, "log", "-1", "--format=%ct", head);
    return {
      path, branch, head, bytes: size && valid ? sizeBytes(path) : null,
      ageDays: ts ? Math.floor((Date.now() / 1000 - Number(ts)) / 86400) : null,
      merged, dirty: [...dirty], remote: valid ? remoteState(path, branch) : "unknown",
      pr: pr ? `#${pr.number}/${pr.isDraft ? "DRAFT" : pr.state}` : null,
      holds, bucket: holds.length ? "hold" : "review", activity: "unknown",
    };
  });
  rows.sort((a, b) => (b.bytes ?? -1) - (a.bytes ?? -1));
  return { base, github: !github ? "off" : pulls ? "queried" : "unavailable", rows };
}

function main() {
  const { values, positionals } = parseArgs({ allowPositionals: true, options: {
    base: { type: "string", short: "b" }, github: { type: "boolean" }, json: { type: "boolean" },
    "no-size": { type: "boolean" }, help: { type: "boolean", short: "h" },
  }});
  if (values.help) {
    console.log("worktree-audit [-b REF] [--github] [--json] [--no-size] [repo-path]");
    return;
  }
  if (positionals.length > 1) throw Error("expected at most one repository path");
  const result = audit(positionals[0] ?? process.cwd(), values.base, !!values.github, !values["no-size"]);
  if (values.json) return console.log(JSON.stringify(result));
  console.log("Base", result.base.ref, result.base.oid, "GitHub", result.github);
  console.table(result.rows.map(({ head, dirty, holds, ...row }) => ({
    ...row, dirty: dirty.join(",") || "clean", holds: holds.join(","),
  })));
}

try { main(); }
catch (error) {
  console.error(error instanceof Error ? error.message : String(error));
  process.exitCode = 1;
}
