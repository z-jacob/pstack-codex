"""Offline durable claim and reconciliation for one private Benny database per workspace."""
import argparse
import json
from pathlib import Path
import re
import sqlite3
import sys
import uuid


def apply(db, command, channel, ts, job="triage", token="", operation="", evidence=""):
    if not re.fullmatch(r"[CG][A-Z0-9]+", channel) or not re.fullmatch(r"[0-9]+\.[0-9]{6}", ts):
        raise ValueError("Expected exact channel and root timestamp")
    if job not in ("triage", "repro"):
        raise ValueError("Invalid job")
    key = f"{job}/{channel}/{ts}"
    if not isinstance(evidence, str) or len(evidence) > 512 or "\n" in evidence:
        raise ValueError("Use a short, non-secret evidence reference")
    if db.is_symlink() or (db.exists() and not db.is_file()):
        raise ValueError("Choose a private regular ledger file")
    if not db.exists():
        if command != "claim":
            raise ValueError("No ledger")
        db.touch(mode=0o600, exist_ok=True)
    con = sqlite3.connect(db, timeout=5)
    try:
        with con:
            con.execute("BEGIN IMMEDIATE")
            con.execute("CREATE TABLE IF NOT EXISTS reports (key TEXT PRIMARY KEY, body TEXT NOT NULL)")
            row = con.execute("SELECT body FROM reports WHERE key=?", (key,)).fetchone()
            state = json.loads(row[0]) if row else {"state": "open", "effects": {}, "events": []}
            effects = state["effects"]
            result = {"id": key}
            if command == "status":
                if not row:
                    raise ValueError("Unknown report")
                return {**result, **{k: v for k, v in state.items() if k != "owner"}}
            if state["state"] == "complete":
                raise ValueError("Already handled")
            if command in ("claim", "recover"):
                if command == "claim" and state.get("owner"):
                    raise ValueError("Claim already held")
                if command == "recover" and (not state.get("owner") or not evidence.strip()):
                    raise ValueError("Confirm the previous writer stopped before recovery")
                result["token"] = state["owner"] = uuid.uuid4().hex
            else:
                if not token or token != state.get("owner"):
                    raise ValueError("Wrong owner")
                pending = [op for op, record in effects.items() if record["state"] != "verified"]
                if command in ("prepare", "verify", "block"):
                    if not re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", operation) or not evidence.strip():
                        raise ValueError("Missing stable operation or evidence")
                    if command == "prepare":
                        if pending or operation in effects:
                            raise ValueError("Duplicate or unresolved operation; reconcile first")
                        effects[operation] = {"state": "prepared", "intent": evidence}
                        result["operation_id"] = f"{key}/{operation}"
                    else:
                        if operation not in pending:
                            raise ValueError("No unresolved operation")
                        effects[operation].update(state="verified" if command == "verify" else "blocked",
                                                  evidence=evidence)
                elif command == "complete":
                    if pending or not evidence.strip():
                        raise ValueError("Missing completion evidence or unresolved operation")
                    state["state"] = "complete"
                    del state["owner"]
                elif command == "release":
                    del state["owner"]
                else:
                    raise ValueError("Unknown command")
            state["events"].append({"command": command, "operation": operation, "ref": evidence})
            con.execute("INSERT OR REPLACE INTO reports VALUES (?,?)", (key, json.dumps(state)))
            result["state"] = state["state"]
            result["unresolved"] = [k for k, v in effects.items() if v["state"] != "verified"]
            return result
    finally:
        con.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("db", type=Path)
    parser.add_argument("command", choices="claim status recover prepare verify block complete release".split())
    args = parser.parse_args()
    try:
        print(json.dumps(apply(args.db, args.command, **json.load(sys.stdin))))
    except (OSError, ValueError, TypeError, sqlite3.Error) as exc:
        sys.exit(str(exc))
