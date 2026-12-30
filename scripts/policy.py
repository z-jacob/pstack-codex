"""Compare a pinned inventory with explicit, reviewed per-path rules."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path

SOURCE = Path(__file__).with_name("templates") / "upstream-policy.tsv"
REPORT = "docs/upstream-coverage.md"
ACTIONS = {"sync": "原文件同步", "transform": "通用格式转换", "patch": "技能专用改写",
           "adapt": "保留适配实现或受保护资源", "skip": "仅留在源码快照"}


def rules(path=SOURCE):
    result = {}
    with path.open(encoding="utf8", newline="") as file:
        for row in csv.DictReader(file, delimiter="\t"):
            name, action = row["path"], row["action"]
            if name in result or action not in ACTIONS:
                raise ValueError(f"Invalid policy entry {name}")
            result[name] = (action, row["approval"])
    return result


def problems(lock, policy):
    files = lock["files"]
    for key in sorted(files.keys() | policy.keys()):
        if key not in policy or key not in files:
            yield f"Unclassified or missing path {key}"
            continue
        action, approved = policy[key]
        if action in ("patch", "adapt") and approved != files[key]["sha256"]:
            yield f"Review {action} for {key}"


def coverage(lock, output):
    policy = rules()
    errors = list(problems(lock, policy))
    if errors:
        raise ValueError("\n".join(errors))
    counts = Counter(a for a, _ in policy.values())
    rows = ["# 上游文件适配清单", "", f"版本 {lock['version']}，共 {len(policy)} 项。由转换器生成。", ""]
    for action, desc in ACTIONS.items():
        rows.append(f"- {action} · {desc} · {counts[action]}")
    rows += ["", "| 源文件 | 策略 | 直接输出 |", "| --- | --- | --- |"]
    for name, (action, _) in sorted(policy.items()):
        dest = name.removeprefix("pstack/")
        if dest == "assets/logo.png":
            dest = "skills/poteto-mode/assets/logo.png"
        if action == "sync" and dest != "LICENSE":
            if dest not in output or sha256(output[dest]).hexdigest() != lock["files"][name]["sha256"]:
                raise ValueError(f"Unexpected sync output for {name}")
        target = dest if dest in output or dest == "LICENSE" else "—"
        rows.append(f"| `{name}` | {action} | {target} |")
    return ("\n".join(rows) + "\n").encode()
