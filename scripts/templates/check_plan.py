"""Validate JSON or one fenced json block in a Markdown plan before assigning work."""
import json
from pathlib import Path, PureWindowsPath
import re
import sys


def overlap(first, second):
    for a in first:
        for b in second:
            left, right = PureWindowsPath(a), PureWindowsPath(b)
            if left == right or left in right.parents or right in left.parents:
                return True
    return False


def validate(plan):
    tasks = plan.get("tasks") if isinstance(plan, dict) else None
    if not isinstance(tasks, list) or not tasks or not isinstance(plan.get("goal"), str) or not plan["goal"].strip():
        raise ValueError("Expected a goal and nonempty tasks")
    graph = {}
    for item in tasks:
        if not isinstance(item, dict):
            raise ValueError("Invalid task")
        for key in ("id", "acceptance", "rollback"):
            if not isinstance(item.get(key), str) or not item[key].strip():
                raise ValueError(f"{item.get('id')} missing {key}")
        name = item["id"]
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", name) or name in graph:
            raise ValueError(f"Invalid or duplicate id {name}")
        for key in ("depends", "files"):
            if not isinstance(item.get(key), list) or any(not isinstance(p, str) for p in item[key]):
                raise ValueError(f"Invalid {name} {key}")
        if not item["files"]:
            raise ValueError(f"Missing files for {name}")
        for path in item["files"]:
            if (any(c in path for c in '\\:*?"<>|') or
                    any(not part or part in (".", "..") or part.endswith((" ", "."))
                        for part in path.split("/"))):
                raise ValueError(f"Use relative paths for {name}")
        if type(item.get("approval", False)) is not bool:
            raise ValueError(f"Invalid approval for {name}")
        graph[name] = set(item["depends"])
    ancestors = {}
    while len(ancestors) < len(tasks):
        ready = [name for name, deps in graph.items() if name not in ancestors and deps <= ancestors.keys()]
        if not ready:
            raise ValueError("Unknown dependency or cycle: " + str(graph.keys() - ancestors.keys()))
        for name in ready:
            ancestors[name] = set(graph[name]).union(*(ancestors[d] for d in graph[name]))
    for i, a in enumerate(tasks):
        for b in tasks[:i]:
            x, y = a["id"], b["id"]
            if x not in ancestors[y] and y not in ancestors[x] and overlap(a["files"], b["files"]):
                raise ValueError(f"Overlapping writes: {x} and {y}. Specify dependencies.")
    return plan


def load(path):
    text = Path(path).read_text("utf-8-sig")
    if Path(path).suffix.lower() == ".md":
        blocks = re.findall(r"^~~~json\s*\n(.*?)^~~~\s*$|^\x60{3}json\s*\n(.*?)^\x60{3}\s*$", text, re.M | re.S)
        if len(blocks) != 1:
            raise ValueError("Expected one fenced json block")
        text = "".join(blocks[0])
    return validate(json.loads(text))


def main():
    try:
        plan = load(sys.argv[1])
        print(f"OK {len(plan['tasks'])} tasks")
    except (OSError, IndexError, ValueError) as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
