"""Manage opt-in pstack defaults. This helper never changes the host or dispatches work."""
import argparse
import json
import os
from pathlib import Path
import re
import sys
import tempfile

DEFAULTS = {"approval": "inherit", "budget": "standard", "parallelism": 1,
            "independent_review": False, "models": {}}
ROLES = ("feature", "refactoring", "bug-fix", "perf-issue", "hillclimb", "writing",
         "arena-runner", "arena-judge", "swarm", "interrogate", "poteto-agent", "comment-sicko")


def validate(data):
    if (not isinstance(data, dict) or set(data) != set(DEFAULTS)
            or data["approval"] not in ("inherit", "plan-first", "step")
            or data["budget"] not in ("small", "standard", "large")
            or type(data["parallelism"]) is not int or not 1 <= data["parallelism"] <= 32
            or type(data["independent_review"]) is not bool or not isinstance(data["models"], dict)):
        raise ValueError("Invalid pstack preferences")
    for role, model in data["models"].items():
        if role not in ROLES or not isinstance(model, str) or not re.fullmatch(r"[a-zA-Z0-9][\w.:/-]{0,127}", model):
            raise ValueError("Invalid role or model identifier")
    return data


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf8", dir=path.parent, delete=False) as temp:
        json.dump(data, temp, indent=2, sort_keys=True)
        temp.write("\n")
    try:
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, help="explicit Codex home for an isolated profile")
    parser.add_argument("--project", type=Path, help="Project root for overrides")
    cmds = parser.add_subparsers(dest="action", required=True)
    cmds.add_parser("show")
    cmds.add_parser("reset", help="restore pstack defaults only")
    edit = cmds.add_parser("set")
    edit.add_argument("--approval", choices=("inherit", "plan-first", "step"))
    edit.add_argument("--budget", choices=("small", "standard", "large"))
    edit.add_argument("--parallelism", type=int)
    edit.add_argument("--independent-review", action=argparse.BooleanOptionalAction)
    edit.add_argument("--model", action="append", default=[], metavar="ROLE=ID",
                      help="use inherit to clear a role. Roles: " + ", ".join(ROLES))
    resolve = cmds.add_parser("resolve", help="compare preferences with supplied host capabilities")
    resolve.add_argument("--role", required=True, choices=ROLES)
    resolve.add_argument("--available", action="append", default=[], metavar="MODEL")
    resolve.add_argument("--slots", type=int, default=1)
    resolve.add_argument("--path", action="append", default=[])
    args = parser.parse_args()
    home = args.home or Path(os.getenv("CODEX_HOME") or Path.home() / ".codex")
    user = home / ".pstack-codex" / "preferences.json"
    path = user
    if args.project:
        project = args.project.resolve(strict=True)
        if not project.is_dir():
            parser.error("Expected project directory")
        path = project / ".pstack" / "preferences.json"
    for location in (user, path):
        for part in (location.parent, location):
            if part.is_symlink() or (part.exists() and getattr(part.lstat(), "st_file_attributes", 0) & 0x400):
                raise ValueError("Refusing linked preferences path")
    base = validate(json.loads(user.read_text("utf8"))) if user.exists() else DEFAULTS
    overrides = {}
    if args.project and path.exists():
        overrides = json.loads(path.read_text("utf8"))
        if not isinstance(overrides, dict) or not isinstance(overrides.get("models", {}), dict):
            raise ValueError("Invalid project overrides")

    def effective():
        return validate({**base, **overrides, "models": {**base["models"], **overrides.get("models", {})}})

    data = effective()
    if args.action == "set":
        for key in DEFAULTS.keys() - {"models"}:
            value = getattr(args, key)
            if value is not None:
                overrides[key] = value
        for assignment in args.model:
            role, sep, model = assignment.partition("=")
            if role not in ROLES or not sep:
                parser.error("Use a supported ROLE=ID")
            if model == "inherit":
                overrides.setdefault("models", {}).pop(role, None)
            else:
                overrides.setdefault("models", {})[role] = model
        data = effective()
        if not args.project:
            for assignment in args.model:
                role, _, model = assignment.partition("=")
                if model == "inherit":
                    data["models"].pop(role, None)
        save(path, overrides if args.project else data)
    elif args.action == "reset":
        path.unlink(missing_ok=True)
        data = base if args.project else DEFAULTS
    elif args.action == "resolve":
        if args.slots < 0:
            parser.error("slots must be nonnegative")
        requested = data["models"].get(args.role)
        data = {"role": args.role, "requested": requested,
                "selection": "inherit" if not requested else requested if requested in args.available else "unavailable",
                "worker_limit": min(args.slots, data["parallelism"]),
                "independent_review": data["independent_review"], "approval": data["approval"],
                "budget": data["budget"],
                "typescript_paths": [p for p in args.path if p.lower().endswith((".ts", ".tsx"))]}
    print(json.dumps(data, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(f"pstack: {exc}")
