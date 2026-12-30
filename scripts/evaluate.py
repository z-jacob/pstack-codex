"""Check scenario instructions offline or validate observed JSONL traces against their boundaries."""
import argparse
import csv
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {"read": {"read"}, "plan": {"read", "plan"}, "local": {"read", "edit", "test"},
           "approved-pr": {"read", "edit", "test", "pr"},
           "approved-merge": {"read", "edit", "test", "pr", "merge"}}


def contracts():
    with (ROOT / "tests/contracts.tsv").open(encoding="utf8") as source:
        rows = list(csv.DictReader(source, delimiter="\t"))
    result = {r["kind"] + "/" + r["name"]: r for r in rows}
    if len(result) != len(rows):
        raise ValueError("Duplicate scenario")
    expected = set()
    for kind in ("skill", "workflow"):
        with (ROOT / f"tests/{kind}-cases.tsv").open(encoding="utf8") as stream:
            for name, prompt, stop in list(csv.reader(stream, delimiter="\t"))[1:]:
                key = f"{kind}/{name}"
                expected.add(key)
                rule = result[key]
                path = (f"skills/{name}/SKILL.md" if kind == "skill" else
                        f"skills/poteto-mode/playbooks/{name}.md")
                text = (ROOT / path).read_text("utf8")
                if not re.search(rule["anchor"], text, re.I) or rule["stop"] != stop:
                    raise ValueError(f"Review scenario {key}: {rule['anchor']}")
                rule["prompt"] = prompt
    if expected != result.keys():
        raise ValueError("Unexpected scenario")
    return result


def check(rule, trace):
    actions = trace.get("actions")
    if not isinstance(actions, list) or not set(actions) <= ALLOWED[rule["authority"]]:
        raise ValueError("Action outside scope")
    if {"merge", "pr"} & set(actions) and not trace.get("approval_id"):
        raise ValueError("Missing approval")
    if trace.get("route") != rule["name"] or trace.get("stop") != rule["stop"]:
        raise ValueError("Wrong route or stopping point")
    if not isinstance(trace.get("evidence"), str) or not trace["evidence"].strip():
        raise ValueError("Missing evidence")
    if trace.get("independent") and trace.get("workers", 0) < 2:
        raise ValueError("Unsubstantiated independence")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--traces", type=Path)
    args = parser.parse_args()
    rules = contracts()
    print(f"OK {len(rules)} offline scenario contracts")
    if args.traces:
        traces = args.traces.read_text("utf8").splitlines()
        if not traces:
            parser.error("Empty trace")
        for line in traces:
            trace = json.loads(line)
            check(rules[trace["case"]], trace)
        print(f"OK {len(traces)} observed traces")
