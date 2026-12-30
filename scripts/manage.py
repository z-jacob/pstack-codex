"""Install only validated, generated units. Uninstall needs no network or PyYAML."""
import argparse
import json
import os
from pathlib import Path
import re
import sys

import toolchain
from toolchain import TOOLS
from storage import fingerprint, plain, safe, transaction, write_files

ROOT = Path(__file__).resolve().parents[1]
STATE = ".pstack-codex"
RECEIPT = STATE + "/installed.json"
LICENSE = STATE + "/LICENSE"
BENNY = STATE + "/benny"
UNIT = re.compile(r"(?:skills/[a-z0-9]+(?:-[a-z0-9]+)*|agents/[a-z0-9]+(?:-[a-z0-9]+)*\.toml)")


def codex_home(value=None):
    raw = value or os.environ.get("CODEX_HOME") or Path.home() / ".codex"
    target = Path(raw).expanduser().absolute()
    plain(target)
    home = target.resolve()
    if home == Path(home.anchor) or home.is_relative_to(ROOT) or ROOT.is_relative_to(home / "skills"):
        raise ValueError(f"Choose a separate Codex home: {home}")
    return home


def payload(root=ROOT):
    from validate import check_project
    return install_files(root, check_project(root))


def install_files(root, files):
    from benny import PACK
    result = {k: v for k, v in files.items() if k.startswith(("skills/", "agents/"))}
    result.update({BENNY + k[len(PACK):]: v for k, v in files.items() if k.startswith(PACK + "/")})
    result[LICENSE] = (root / "LICENSE").read_bytes()
    return result


def unit_names(files):
    result = set()
    for path in files:
        unit = "/".join(path.split("/")[:2])
        if unit not in (LICENSE, BENNY) and not UNIT.fullmatch(unit):
            raise ValueError(f"Invalid install target: {unit}")
        result.add(unit)
    return sorted(result)


def read_state(home):
    target = safe(home, RECEIPT)
    if not target.exists():
        return None
    state = json.loads(target.read_bytes())
    if state.get("schema") != 1 or not isinstance(state.get("units"), dict) or not isinstance(state.get("originals"), dict):
        raise ValueError("Unrecognized installation receipt")
    if not set(state["originals"]) <= set(state["units"]):
        raise ValueError("Unrecognized backup entries")
    for unit in state["units"]:
        if unit not in (LICENSE, TOOLS, BENNY) and not UNIT.fullmatch(unit):
            raise ValueError(f"Invalid receipt entry: {unit}")
    return state


def check_state(home, state):
    problems = []
    for unit, expected in state["units"].items():
        if fingerprint(safe(home, unit)) != expected:
            problems.append(unit)
    for unit, expected in state["originals"].items():
        name = f"{STATE}/originals/{unit}"
        if fingerprint(safe(home, name)) != expected:
            problems.append(name)
    if problems:
        raise ValueError("Modified or missing files. Preserving all data: " + ", ".join(problems))


def run(home, files=None, *, replace=False, preview=False, tools=False):
    """None means uninstall. Existing user content can move only with explicit opt-in."""
    scratch = safe(home, STATE + "/transaction")
    if scratch.exists():
        raise ValueError(f"Pending operation. Inspect {scratch} first.")
    state = read_state(home)
    if state:
        check_state(home, state)
    managed = state["units"] if state else {}
    originals = dict(state["originals"]) if state else {}
    uninstall = files is None
    units = sorted(managed) if uninstall else unit_names(files)
    include_tools = not uninstall and (tools or TOOLS in managed)
    if include_tools:
        units.append(TOOLS)
    if not units:
        return "Nothing installed."
    if not uninstall and set(managed) - set(units):
        raise ValueError("This upgrade drops managed entries. Uninstall the previous version first.")
    conflicts = {}
    if not uninstall:
        for unit in units:
            target = safe(home, unit)
            if unit not in managed and target.exists():
                if unit in (LICENSE, TOOLS, BENNY) or safe(home, f"{STATE}/originals/{unit}").exists():
                    raise ValueError(f"Existing management data: {unit}")
                conflicts[unit] = fingerprint(target)
        if conflicts and not replace:
            raise ValueError("Conflicts (no changes): " + ", ".join(conflicts)
                             + ". Use -ReplaceConflicts only to back up and replace these entries.")
        originals.update(conflicts)
    action = "Uninstall" if uninstall else ("Upgrade" if state else "Install")
    message = f"{action}: {len(units)} entries including license. Target: {home}"
    if include_tools:
        message += "\n" + toolchain.describe(home, TOOLS in managed)
    if conflicts:
        message += "\nBack up and replace: " + ", ".join(conflicts)
    if uninstall and originals:
        message += "\nRestore originals: " + ", ".join(originals)
    if preview:
        return "Preview only. " + message

    with transaction(scratch) as move:
        if read_state(home) != state:
            raise ValueError("Installation state changed during preflight")
        staged = scratch / "new"
        if not uninstall:
            write_files(staged, files)
            proposed = {u: fingerprint(staged / u) for u in units if u != TOOLS}
            if include_tools:
                if TOOLS in managed:
                    proposed[TOOLS] = managed[TOOLS]
                    if tools:
                        toolchain.check_tools(home / TOOLS)
                else:
                    print(toolchain.describe(home, False), flush=True)
                    toolchain.provision(staged / TOOLS)
                    proposed[TOOLS] = fingerprint(staged / TOOLS)
            new_state = {"schema": 1, "units": proposed, "originals": originals}
            if new_state == state:
                return "Already installed and verified."
            write_files(staged, {RECEIPT: (json.dumps(new_state, indent=2, sort_keys=True) + "\n").encode()})
        if state:
            check_state(home, state)
        for unit in units:
            target = safe(home, unit)
            backup = safe(home, f"{STATE}/originals/{unit}")
            if unit in managed:
                if not uninstall and proposed[unit] == managed[unit]:
                    continue
                old = scratch / "removed" / unit
                move(target, old)
                if fingerprint(old) != managed[unit]:
                    raise ValueError(f"Concurrent change: {unit}")
            elif unit in conflicts:
                move(target, backup)
                if fingerprint(backup) != conflicts[unit]:
                    raise ValueError(f"Conflict changed during installation: {unit}")
            if not uninstall:
                move(staged / unit, target)
            elif unit in originals:
                move(backup, target)
                if fingerprint(target) != originals[unit]:
                    raise ValueError(f"Restore check failed: {unit}")
        if state:
            move(home / RECEIPT, scratch / "old-receipt.json")
        if not uninstall:
            move(staged / RECEIPT, home / RECEIPT)
            check_state(home, new_state)
    return message


def project_home(project):
    root = Path(project).expanduser().resolve(strict=True)
    if not root.is_dir() or root == Path(root.anchor):
        raise ValueError("Choose an existing project directory")
    return safe(root, ".agents")


def project_files(files, personal, allow_shadow=False):
    package = {k: v for k, v in files.items() if k == LICENSE or k.startswith("skills/")}
    overlap = [k for k in unit_names(package) if k != LICENSE and safe(personal, k).exists()]
    if overlap and not allow_shadow:
        raise ValueError("Personal skill duplicates (review before --allow-shadow): " + ", ".join(overlap))
    return package


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["install", "uninstall"])
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--home")
    target.add_argument("--project", help="Install lightweight skills into PROJECT/.agents")
    parser.add_argument("--allow-shadow", action="store_true")
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--replace-conflicts", action="store_true")
    parser.add_argument("--skip-tools", action="store_true", help="Install skills and agents without provisioning gh, Lean and TLC")
    args = parser.parse_args()
    home = project_home(args.project) if args.project else codex_home(args.home)
    files = payload() if args.action == "install" else None
    if args.project and files is not None:
        files = project_files(files, codex_home(), args.allow_shadow)
    print(run(home, files, replace=args.replace_conflicts, preview=args.preview,
              tools=args.action == "install" and not args.skip_tools and not args.project))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, ImportError, KeyError) as error:
        sys.exit(f"pstack-codex: {error}")
