// Node adapter for the locked upstream watch-pr engine. No package installation.
import { parseArgs as parseOptions } from "node:util";
import { setTimeout as delay } from "node:timers/promises";
import {
  GhGitHubReader,
  WatcherQueryError,
  discoverStack,
  resolveContext,
} from "./github.ts";
import {
  runQueued,
  runSimple,
  statusQueryVerdict,
  verdictFactory,
  type WatchClock,
} from "./policy.ts";
import { renderJson, renderPretty } from "./render.ts";
import type * as T from "./types.ts";
import { nonEmpty, parsePrNumber } from "./types.ts";

const usage = `watch-pr [--owner OWNER --repo REPO] [--pr NUMBER]
  --stack                         discover related open PRs
  --queued-stack [--stack-prs N,N]  follow a fixed bottom-to-top queue
  --status-only                   inspect once, without waiting for readiness
  --interval SECONDS              poll interval (60)
  --sweep-interval SECONDS        queue sweep interval (300)
  --timeout SECONDS               polling deadline (0 disables it)
  --max-query-errors N            consecutive failure budget (5)
  --allow-draft                   ignore the draft gate
  --pretty                        format a human-readable report
Output: JSON (NDJSON while polling). No PR mutations.
`;

const flag = { type: "boolean" } as const;
const value = { type: "string" } as const;

export function parseArgs(argv: readonly string[]) {
  const { values: args } = parseOptions({
    args: [...argv], strict: true, allowPositionals: false,
    options: {
      owner: value, repo: value, pr: value, stack: flag, "queued-stack": flag,
      "stack-prs": value, "status-only": flag, pretty: flag, "allow-draft": flag,
      interval: value, "sweep-interval": value, timeout: value, "max-query-errors": value,
    },
  });
  const queued = args["queued-stack"];
  if (queued && args.stack) throw Error("--stack conflicts with --queued-stack");
  if (args["stack-prs"] !== undefined && !queued) throw Error("--stack-prs requires --queued-stack");
  const mode: T.WatchMode = queued ? "queued-stack" : args.stack ? "stack" : "single";
  function number(text: string) {
    if (!/^#?[0-9]+$/.test(text.trim())) throw Error("expected a positive PR number");
    return parsePrNumber(Number(text.trim().replace(/^#/, "")));
  }
  const stackPrs = args["stack-prs"]?.split(",").map(number) ?? [];
  if (new Set(stackPrs).size !== stackPrs.length) throw Error("duplicate PR in --stack-prs");
  function seconds(name: "interval" | "sweep-interval" | "timeout", fallback: number) {
    const raw = args[name];
    if (raw === undefined) return fallback;
    const n = Number(raw);
    if (!raw.trim() || !Number.isFinite(n) || n < 0 ||
        (name !== "timeout" && (n < 0.001 || n * 1000 > 2147483647)))
      throw Error(`option '--${name} <seconds>' argument '${raw}' is invalid`);
    return n;
  }
  const maxQueryErrors = Number(args["max-query-errors"] ?? 5);
  if (!Number.isSafeInteger(maxQueryErrors) || maxQueryErrors < 1)
    throw Error("--max-query-errors requires a positive integer");
  return {
    owner: args.owner ?? null, repo: args.repo ?? null,
    pr: args.pr === undefined ? null : number(args.pr), mode, stackPrs,
    statusOnly: !!args["status-only"], pretty: !!args.pretty,
    polling: {
      interval: seconds("interval", 60), sweepInterval: seconds("sweep-interval", 300),
      timeout: seconds("timeout", 0), maxQueryErrors, allowDraft: !!args["allow-draft"],
    },
  };
}

export interface CliRuntime {
  readonly reader: T.GitHubReader;
  readonly clock: WatchClock;
  readonly stdout: (value: string) => void;
  readonly stderr: (value: string) => void;
}
function realRuntime(): CliRuntime {
  return {
    reader: new GhGitHubReader(),
    clock: {
      now: () => performance.now() / 1_000,
      observedAt: () => new Date().toISOString(),
      sleep: async (seconds) => {
        await delay(seconds * 1_000);
      },
    },
    stdout: (value) => process.stdout.write(value),
    stderr: (value) => process.stderr.write(value),
  };
}
export async function main(
  argv: readonly string[],
  runtime: CliRuntime = realRuntime()
): Promise<number> {
  if (argv.includes("--help") || argv.includes("-h")) {
    runtime.stdout(usage);
    return 0;
  }
  let options: ReturnType<typeof parseArgs>;
  try {
    options = parseArgs(argv);
  } catch (error) {
    runtime.stderr("error: " + (error instanceof Error ? error.message : String(error)) + "\n");
    return 64;
  }
  const render = options.pretty ? renderPretty : renderJson;
  const emit = (verdict: T.ProgressVerdict): void =>
    runtime.stdout(render(verdict));
  let contexts: T.NonEmpty<T.PrContext>;
  try {
    const seed = await resolveContext({
      reader: runtime.reader,
      owner: options.owner,
      repo: options.repo,
      pr: options.pr ?? options.stackPrs[0] ?? null,
    });
    contexts =
      nonEmpty(options.stackPrs.map((number) => ({ ...seed, number }))) ??
      (options.mode === "single"
        ? [seed]
        : await discoverStack(runtime.reader, seed));
  } catch (error) {
    if (!(error instanceof WatcherQueryError)) throw error;
    const verdict = statusQueryVerdict(
      verdictFactory(runtime.clock, options.mode),
      1,
      error.failure
    );
    runtime.stdout(render(verdict));
    return verdict.exitCode;
  }
  const dependencies = { reader: runtime.reader, clock: runtime.clock, emit };
  const verdict =
    options.mode === "queued-stack" && !options.statusOnly
      ? await runQueued({ dependencies, contexts, options: options.polling })
      : await runSimple({
          dependencies,
          contexts,
          mode: options.mode,
          statusOnly: options.statusOnly,
          options: options.polling,
        });
  runtime.stdout(render(verdict));
  return verdict.exitCode;
}

if (import.meta.main === undefined) throw Error("Use Node.js 24.15 or later");
if (import.meta.main) process.exitCode = await main(process.argv.slice(2));
