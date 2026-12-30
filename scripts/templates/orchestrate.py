"""Durable task coordination. No commands are executed and no agents are launched."""
import argparse
import json
from pathlib import Path
import sqlite3
import sys
import time
import uuid

from check_plan import load, validate


def initial(plan, slots):
    validate(plan)
    if not 1 <= slots <= 32:
        raise ValueError("Choose 1 to 32 slots")
    return {"plan": plan, "slots": slots, "paused": False,
            "tasks": {t["id"]: {"state": "pending", "attempts": 0} for t in plan["tasks"]},
            "history": []}


def change(data, action, name="", actor="", evidence="", token="", timeout=3600):
    tasks = data["tasks"]
    now = time.time()
    if action in ("pause", "resume"):
        data["paused"] = action == "pause"
    else:
        if name not in tasks:
            raise ValueError("Unknown task")
        spec = next(t for t in data["plan"]["tasks"] if t["id"] == name)
        task = tasks[name]
        state = task["state"]
        if not actor.strip():
            raise ValueError("Name the owner or reviewer")
        if action != "start" and not evidence.strip():
            raise ValueError("Provide evidence or a recovery reason")
        if action == "approve" and state == "pending" and spec.get("approval"):
            task["approval"] = evidence
        elif action == "start" and state == "pending":
            busy = [t for t in tasks.values() if t["state"] == "running"]
            if data["paused"] or len(busy) >= data["slots"] or any(t["owner"] == actor for t in busy):
                raise ValueError("Paused or no available owner/slot")
            if any(tasks[d]["state"] != "done" for d in spec["depends"]):
                raise ValueError("Unverified dependency")
            if spec.get("approval") and not task.get("approval"):
                raise ValueError("Approval required")
            if not 1 <= timeout <= 604800:
                raise ValueError("Timeout must be 1 to 604800 seconds")
            task.update(state="running", owner=actor, attempt=uuid.uuid4().hex,
                        deadline=now + timeout, attempts=task["attempts"] + 1)
        elif action in ("submit", "fail") and state == "running":
            if actor != task["owner"] or token != task["attempt"]:
                raise ValueError("Stale attempt or wrong owner")
            if action == "submit" and now > task["deadline"]:
                raise ValueError("Timed out; confirm the worker stopped before recovery")
            task.update(state="review" if action == "submit" else "failed", result=evidence)
        elif action == "recover" and state == "running" and now > task["deadline"]:
            task.update(state="failed", result=evidence)
        elif action in ("accept", "reject") and state == "review":
            if actor.casefold() == task["owner"].casefold() or not token or token != task["attempt"]:
                raise ValueError("Require another reviewer and the current attempt")
            task.update(state="done" if action == "accept" else "failed", reviewer=actor, verdict=evidence)
        elif action == "retry" and state == "failed" and task["attempts"] < 3:
            tasks[name] = {"state": "pending", "attempts": task["attempts"]}
        else:
            raise ValueError(f"Cannot {action} from {state}")
    data["history"].append(dict(time=now, actor=actor, task=name, action=action,
                                attempt=tasks.get(name, {}).get("attempt"), evidence=evidence))


def operate(path, action, plan=None, slots=1, **kwargs):
    path = Path(path)
    if path.is_symlink() or (action != "init" and not path.is_file()):
        raise ValueError("Choose an existing regular state file or init first")
    if action == "init":
        state = initial(plan, slots)
        path.touch(exist_ok=False, mode=0o600)
    db = sqlite3.connect(path)
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            if action == "init":
                db.execute("CREATE TABLE program (id INTEGER PRIMARY KEY, body TEXT NOT NULL)")
            else:
                state = json.loads(db.execute("SELECT body FROM program WHERE id=1").fetchone()[0])
                validate(state["plan"])
                if action != "status":
                    change(state, action, **kwargs)
            if action != "status":
                db.execute("INSERT OR REPLACE INTO program VALUES (1, ?)", (json.dumps(state),))
        return state
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    parser.add_argument("action", choices="init status pause resume approve start submit fail recover retry accept reject".split())
    parser.add_argument("name", nargs="?", default="")
    parser.add_argument("--plan", type=load)
    parser.add_argument("--slots", type=int, default=1)
    parser.add_argument("--timeout", type=int, default=3600)
    for key in ("actor", "evidence", "token"):
        parser.add_argument("--" + key, default="")
    try:
        result = operate(**vars(parser.parse_args()))
        print(json.dumps(result, indent=2))
    except (ValueError, OSError, sqlite3.Error) as error:
        sys.exit(str(error))
