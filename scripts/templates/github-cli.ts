import { existsSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";

export function githubCli(): string {
  const home = process.env.CODEX_HOME || join(homedir(), ".codex");
  const managed = join(home, ".pstack-codex", "tools", "gh", "bin", "gh.exe");
  return process.platform === "win32" && existsSync(managed) ? managed : "gh";
}

export const readOnlyEnv: NodeJS.ProcessEnv = {
  ...process.env, GH_PROMPT_DISABLED: "1", GH_NO_UPDATE_NOTIFIER: "1",
  GIT_OPTIONAL_LOCKS: "0", GIT_TERMINAL_PROMPT: "0", GIT_NO_LAZY_FETCH: "1",
};

// A parent Git hook may export these. Each query must inspect its own checkout.
for (const key of ["GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"])
  delete readOnlyEnv[key];
