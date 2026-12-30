"""Codex-specific rewrites for pstack entries. Do not execute upstream helpers."""
from pathlib import Path
import re

TEMPLATES = Path(__file__).with_name("templates")
DESCRIPTIONS = {
    "tdd": "Use for explicit test-first requests or a bug with a cheap, clear local regression target. Avoid expensive or speculative harness work.",
    "principle-guard-the-context-window": "Scope long outputs and keep evidence locations available. Delegate only within the approved scope.",
    "show-me-your-work": "Keep a local TSV of decisions and evidence. Commit only when the user authorizes it.",
    "maintain-verification-skill": "Check feature coverage against source and live behavior. Report gaps and prepare verified corrections.",
    "poteto-mode": "Plan and verify an engineering task in Codex using pstack skills and the user's confirmation points.",
    "setup-pstack": "Check pstack prerequisites and manage session or opt-in persistent preferences for Codex.",
    "make-bot-ui": "Build a local button UI for an existing webhook or a mock. No hosted routine provisioning.",
    "no-comments": "Review redundant and stale comments within a diff. Preserve meaningful constraints.",
    "arena": "Compare independent candidate solutions where available, then synthesize and verify the result.",
    "swarm": "Partition a task into slices, collect evidence and report coverage. Parallel execution requires authorized delegation.",
    "recall": "Reconstruct recent work on a topic from accessible project history, authorized conversations and live state.",
}
LIMITS = {
    "setup-pstack": "默认使用会话偏好，可显式保存独立的用户设置，不修改 Codex 全局规则",
    "make-bot-ui": "仅支持已有 webhook 或本地模拟，不创建云端例程",
    "poteto-mode": "已接入 23 个工作流程，实际委派取决于宿主能力及授权",
    "poteto-help": "提供技能索引和工作流程入口",
    "no-comments": "可调用 comment-sicko 做只读审查，无法独立复核时会说明",
    "arena": "并行与独立评审取决于当前会话，允许顺序比较",
    "interrogate": "无独立评审时只报告本地复现的结果",
    "swarm": "可顺序分片，不保证云端隔离或模型竞赛",
    "automate-me": "仅使用获准的项目对话和用户提供的材料",
    "recall": "历史记录范围取决于用户授权和可用数据源",
    "show-me-your-work": "Windows 可用 Git Bash 写日志，跨模型审计取决于授权和工具",
    "statechart": "须另行检查运行时、TLC 或 Lean 工具链",
    "ketchup-video": "Windows 下显式指定字体，需视频渲染和逐帧检查工具",
    "no-prose": "盲测需要独立环境，缺少隔离时只做有依据的对照",
    "typescript-best-practices": "poteto-mode 按文件后缀路由，不注册全局路径触发器",
    "maintain-verification-skill": "默认顺序审查，实测需要项目运行环境",
    "figure-it-out": "遵守用户确认点，委派取决于会话能力",
}
HISTORY = ("Use only the active conversation, user-provided material, and authorized history "
           "scoped to this project. Do not scan private session directories. State any gaps.")
DELEGATION = ("Check the user's requested scope and available Codex tools first. Delegate only "
              "when authorized. Otherwise work sequentially, label self-review, and report "
              "any unmet independence or concurrency requirement.")
CHECKPOINT = ("Honor the user's approval checkpoints before editing or continuing. "
              "Do not infer permission to publish, send messages, or change shared state.")
# Replace host-specific paragraphs by their unique opening words. Fail on drift.
LINES = {
    "benchmark-checklist": {
        "- Check the load average": "- Measure load and CPU count. On Windows use Get-CimInstance Win32_Processor and [Environment]::ProcessorCount. Elsewhere use uptime and nproc where available. Interleave samples on a busy host and report noise.",
    },
    "correct": {
        "Then fix the most frequent": "Within approved scope, address the most frequent classes. For review-only requests report evidence without changes. Prove checks fail on real past mistakes. Commit or trigger remote CI only if authorized. Document exceptions with their justification and expiry.",
    },
    "blast-radius": {
        "6. For a big or wide change": "6. For a wide change, compare independent hypotheses using arena if authorized. Require separate permission and actual availability for different models. Label a single review as such.",
    },
    "maintain-verification-skill": {
        "- **changed**": "- **changed** — verified corrections are ready for review.",
        "6. **Ship or stop.**": "6. **Ship or stop.** Reread changes and report coverage. Publish one PR only for verified changes with explicit permission. If clean or blocked, report the result without publication.",
    },
    "arena": {
        "3. Pick the runners": "3. Choose at least two independent approaches. Use the session model by default. Name different models only when explicitly requested and available.",
        "Spawn all N subagents": "For every candidate use the same task and grounding, a separate output path, and a short rationale explaining alternatives. Compare sequential designs if delegation is unavailable.",
        "After all Phase B": "When authorized and available, have a read-only independent judge score each anonymous candidate against each criterion. Report if no independent judge or different vendor was available. Continue to Phase D.",
    },
    "swarm": {
        "3. Pick the worker model": "3. Use the current model. For a requested model race, verify the available models before promising coverage. A sequential pass cannot establish a race winner.",
        "Spawn all N workers": "Dispatch independent slices using available Codex delegation tools when permitted. Keep outputs disjoint. For sequential work, record evidence per slice.",
        "When a worker must": "Specify the base commit in the brief. Verify the checkout before measuring it.",
    },
    "interrogate": {
        "Run Phase A steps": "Use [arena](../arena/SKILL.md) phases A and B to assign independent failure hypotheses. Include scoped uncommitted changes in each isolated test environment. For a direct review, probe each hypothesis yourself and label the coverage. Use this brief:",
    },
    "how": {
        "Spawn one Task": "Explore the code read-only. Follow this brief in the current session:",
        "Present the subagent": "Present the explanation with concrete source paths. Distinguish observed behavior from inference.",
    },
    "automate-me": {
        "Locate the active": HISTORY,
        "Survey recent agent": "Survey available evidence for recurring patterns and cite examples. If history is unavailable, proceed to the interview. Look for:",
        "Shape: one or two": "Ask one or two questions at a time. Start broad, then follow up on the areas the user chose. Leave room for a free-text answer.",
        "Mining misses intent": "Ask concise questions about preferences missing from the evidence. Offer choices when helpful.",
        "- Frontmatter `disable-model": "- Use `agents/openai.yaml` with `policy.allow_implicit_invocation: false` only if the user wants explicit invocation.",
        "Work in a worktree": "Save the approved draft at the agreed location. Check its frontmatter and references. Do not publish it without authorization.",
    },
    "recall": {
        "Transcripts live": HISTORY,
        "3. Fan out": "3. Search relevant history by topic and date within that scope. Group decisions, open threads, corrections and artifacts by conversation. Cite available identifiers. Do not invent IDs.",
        "4. Sweep": "4. For a named topic, check relevant, authorized sources such as commits, issues and incident reports. Identify what shipped, what was reverted and what remains unresolved. Report gaps.",
        "5. Verify": "5. Compare recalled claims with live files, git history and accessible PRs. Distinguish transcript evidence from inference.",
    },
    "show-me-your-work": {
        "Before handing back, spawn": "Where authorized and available, ask an independent reviewer to check the scoped trail against the evidence. If unavailable, report the missing review. Check for:",
        "Every reply for a run": "End with an Attention section. Name only a verified reviewer or label independent review unavailable. Reference specific rows for each concern.",
    },
    "principle-never-block-on-the-human": {
        "The human supervises": "Proceed independently within an authorized step. A requested pause or plan review always ends that step.",
        "- Proceed, then present.": "- Choose reversible implementation details within the agreed scope and explain the result.",
        "- Reversible actions": "- Reversibility does not expand the user's authorization.",
    },
    "no-prose": {
        "5. Grade blinded diffs": "5. Grade blinded diffs and built artifacts only. Strip branch names, commit SHAs and agent notes. Counterbalance comparisons. Use automated probes and a separate judge when authorized. If a cross-vendor judge is required and unavailable, report the gap and leave the blind result pending.",
        "Follow the [Eval": "Follow the [eval playbook](../poteto-mode/playbooks/eval.md). For the blinded comparison below, hide the condition labels from the grader and fix the rubric before scoring. Report missing isolation or execution support.",
    },
}

def required(body, old, new, count=1):
    if body.count(old) != count:
        raise ValueError(f"Expected {count} match for {old!r}, found {body.count(old)}")
    return body.replace(old, new)


def replace_line(body, prefix, value):
    body, count = re.subn("^" + re.escape(prefix) + ".*$", lambda _: value, body, flags=re.M)
    if count != 1:
        raise ValueError(f"Expected one paragraph starting {prefix!r}, found {count}")
    return body


def template(name, body, names):
    path = TEMPLATES / (name + ".md")
    if not path.exists():
        return body
    out = path.read_text(encoding="utf8")
    if name == "poteto-help":
        table = body[body.index("| The user wants"):body.index("If a skill directory")].strip()
        table = required(table, ', as cloud agents', ' when permitted', 1)
        table = required(table, 'Have different models review a diff and try to break it', 'Reproduce failures in a diff', 1)
        table = required(table, "Strip comments before review, using a reviewer that didn't write them", 'Review stale comments', 1)
        table = required(table, 'Pick a model for each role and a reasoning budget', 'Set session preferences or explicitly save role defaults', 1)
        table = required(table, 'Build a page whose buttons wake a Grok Bot over a webhook', 'Connect a local UI to an existing webhook or mock', 1)
        out = required(out, "{{catalog}}", table)
    if name == "poteto-mode":
        principles = body[body.index("## Principles"):body.index("## Autonomy")].strip()
        principles = replace_line(principles, "Read the leaf", "Read the linked principle when it applies.")
        principles = replace_line(principles, "- **Never Block", "- **Never Block on the Human.** Make routine choices within an approved step and stop at every requested checkpoint.")
        principles = required(principles, "Route bulk to subagents", "Process bulk in scoped batches")
        def link(match):
            label = match[1]
            key = "principle-" + re.sub("[^a-z0-9 -]", "", label.lower()).replace(" ", "-")
            if key == "principle-sequence-work-into-verifiable-units":
                key = "principle-sequence-verifiable-units"
            if key not in names:
                raise ValueError(f"Unknown principle {label}")
            return f"- [**{label}**](../{key}/SKILL.md)."
        principles = re.sub(r"^- \*\*([^*]+?)\.?\*\*(?: \(\*\*principle-sequence-verifiable-units\*\*\)\.)?", link, principles, flags=re.M)
        out = required(out, "{{principles}}", principles)
    return out


def adapt(name, body, names):
    body = template(name, body, names)
    for prefix, value in LINES.get(name, {}).items():
        body = replace_line(body, prefix, value)
    if name == "swarm":
        body = required(body, "and respawn that worker once", "and repeat that slice once if permitted")
        body = required(body, "If a worker drops out, proceed with N-1 and note it.", "On dropout, preserve completed results and mark the missing slice. Never claim coverage or a race winner without adequate evidence.")
    if name == "arena":
        body = required(body, "If a candidate produces no output, proceed with N-1 and note the dropout.", "Record dropouts. Fewer than two viable outputs permit only a single-candidate review. Do not rank or claim consensus.")
    if name == "teach":
        body = required(body, "Run them in parallel and combine the results.", "Combine both results, working sequentially unless parallel review is authorized.")
    if name == "recall":
        body = required(body, "cite chat findings by UUID", "cite chat findings by available conversation reference")
        body = required(body, "One specific prior chat to resume is the `session-pickup` playbook, not this.", "For a single handoff, use [session pickup](../poteto-mode/playbooks/session-pickup.md).")
    if name == "reflect":
        body = required(body, "Read the whole transcript.", "Read the available conversation and identify any gaps.")
    if name == "figure-it-out":
        body = required(body, "(it runs **arena**)", "(**arena** is optional)")
        body = required(body, "Then execute the design.", "For plan-only work, return the checklist and stop. For staged work, wait for confirmation before executing only the next approved unit.")
        body = replace_line(body, "Log the run via", "Log the run via the **show-me-your-work** skill. Keep the trail local unless the user authorized including it in a commit.")
    if name == "ketchup-video":
        body = required(body, "## Render", "## Render\n\nOn Windows, when using FFmpeg drawtext, specify an existing font file with the needed glyphs. Test a short sample before rendering the full video. Inspect a decoded frame and check stream duration with ffprobe. If font lookup fails, render the subtitle in the source frame.")
    if name == "statechart":
        body = required(body, "## Run\n", "## Run\n\nFor a personal installation on Windows, check `.pstack-codex/tools` under the active Codex home. If the managed tools are present, set `LEAN_SYSROOT` to its `lean` directory and `TLA2TOOLS` to its `tlc/tla2tools.jar` for the Node process. The included `activate.ps1` sets these paths for a PowerShell session. No system settings need to change.\n", 1)
        body = replace_line(body, "The first TLA+ run", "For TLA+, check for `TLA2TOOLS` pointing to a trusted TLC jar and Java 11 or later. Without that variable the runner uses mise and may download tools. Check availability and authorization before provisioning. Report a missing toolchain instead of claiming a verification. `--tactics` applies only to Lean files.")
        body = required(body, "### Lean 4 proofs", "### Lean 4 proofs\n\nOn native Windows use a compatible local Lean toolchain. The bundled download table covers only macOS and Linux. Replaying saved facts tests rendering only and cannot establish that the current theorem checks.")
    if name == "show-me-your-work":
        start = body.index("Read this run's transcript")
        end = body.index("Walk this run's rows", start)
        body = body[:start] + HISTORY + " " + body[end:]
        body = required(body, "## Logging a row", "## Logging a row\n\nOn Windows resolve Bash from PATH or the Git for Windows bin directory, and pass the script and each argument separately. If Bash is unavailable, use a native TSV writer with the same escaping. For inspection use PowerShell Import-Csv with the tab delimiter.")
        body = replace_line(body, "Commit it only when", "Keep the trail local unless the user authorized committing it.")
    if name == "architect":
        body = required(body, "run the **arena** skill instead of sketching alone.",
                            "consider [arena](../arena/SKILL.md) if independent attempts are authorized.")
    if name == "maintain-verification-skill":
        body = required(body, "One read-only subagent per feature file, launched concurrently.",
                            "Use a read-only pass per feature, sequentially unless parallel review is authorized.")
    if name == "create-formal-verification-skill":
        body = required(body, "Write a project-local skill with", "Write a project-local skill in `.agents/skills/` with")
    if name == "no-prose":
        body = required(body, "`.cursor/rules/**`, ", "")
    if name == "automate-me":
        body = required(body, "Cursor's built-in `create-skill`", 'Codex `$skill-creator`', 2)
        body = required(body, '`create-skill`', '`$skill-creator`', 4)
        body = required(body, '`AskQuestion`', 'a concise question', 1)
        body = required(body, '`/<handle>-mode`', '`$<handle>-mode`', 1)
    body = (body.replace("~/.cursor/skills/", "~/.agents/skills/")
            .replace(".cursor/skills/", ".agents/skills/")
            .replace("/tmp/arena-","<temp>/arena-")
            .replace("`/visualize`", "an available visualization tool")
            .replace("a an available visualization tool chart", "a chart")
            .replace("todolist", "checklist")
            .replace("Pick each subagent's reasoning level for the job, per the Subagents section of the **poteto-mode** skill.", ""))
    notes = []
    if name == "principle-guard-the-context-window":
        notes.append("For long logs, keep the file path, relevant line range and a short summary. Delegate only within approved scope.")
    if name == "principle-exhaust-the-design-space":
        notes.append("Compare two or three distinct prototypes side by side under the same conditions before choosing a design.")
    if name == "principle-migrate-callers-then-delete-legacy-apis":
        notes.append("When the conditions below hold, migrate every internal caller and its tests. Confirm no references remain before deleting the old entry point.")
    if name == "show-me-your-work":
        notes.append("For test claims include the exact command and observed outcome in the report. Link the relevant evidence from the decision log.")
    if name == "typescript-best-practices":
        notes.append("Apply only to TypeScript files matching `**/*.ts` or `**/*.tsx`.")
    if name in {"arena", "swarm", "interrogate", "figure-it-out", "maintain-verification-skill", "show-me-your-work"}:
        notes.append(DELEGATION + " Follow [delegation and model selection](../poteto-mode/references/delegation.md) before dispatch.")
    if name in {"architect","automate-me","figure-it-out","reflect","no-prose","correct","create-verification-skill","create-formal-verification-skill"}:
        notes.append(CHECKPOINT)
    if notes:
        title, _, rest = body.strip().partition("\n")
        intro = "\n\n".join(notes)
        body = f"{title}\n\n{intro}\n\n{rest.lstrip()}" if title.startswith("# ") else intro + "\n\n" + body.strip()
    # Bold and inline-code mentions are often the only references to other skills.
    # Keep source examples intact and provide navigable pointers to those siblings.
    refs = set()
    for label in re.findall(r"(?:\*\*|`)([a-z][a-z-]*)(?:\*\*|`)", body):
        target = label if label in names else "principle-" + label
        if target in names and target != name and f"](../{target}/SKILL.md)" not in body:
            refs.add(target)
    if refs:
        body = body.rstrip() + "\n\n## Related skills\n\n" + "\n".join(
            f"- [{target}](../{target}/SKILL.md)" for target in sorted(refs)
        )
    return "\n".join(line.rstrip() for line in body.strip().splitlines()) + "\n"
