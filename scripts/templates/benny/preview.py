"""Evaluate a synthetic Benny report locally. No network, subprocess or write operations."""
import argparse
import json
from pathlib import Path
import re
import sys

import yaml

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "templates/configuration.example.yaml"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def source(config, event):
    require(config["schema_version"] == 1 and type(config["automations"]["enabled"]) is bool,
            "invalid schema or activation setting")
    slack = config["slack"]
    require(slack["allow_source_root_posts"] is False and slack["allow_worker_slack_writes"] is False
            and config["repository"]["draft_only"] is True
            and config["tracker"]["require_compensation_action"] is True, "unsafe configuration")
    channel = slack["source_channel_id"]
    identity = slack["triage_identity_user_id"]
    require(re.fullmatch(r"[CG][A-Z0-9]+", channel) and re.fullmatch(r"[UW][A-Z0-9]+", identity)
            and slack.get("operations_channel_id") != channel, "invalid source or identity")
    trigger = event["trigger"]
    parent = event["parent"]
    require(trigger["source_channel_id"] == channel and not any(trigger.get(k) for k in
            ("bot_id", "subtype", "replay", "deleted", "edited")), "not a new source report")
    ts = trigger.get("message_ts", trigger.get("ts"))
    require(isinstance(ts, str) and re.fullmatch(r"[0-9]+\.[0-9]{6}", ts)
            and trigger.get("ts", ts) == ts and trigger.get("thread_ts", "") in ("", ts),
            "missing, conflicting or non-root timestamp")
    require(parent["live"] is True and parent["channel"] == channel and parent["ts"] == ts
            and not parent.get("deleted") and re.fullmatch(r"https://\S+", parent["permalink"]),
            "source parent unavailable")
    return channel, ts, identity


def classify(facts):
    category = facts["classification"]
    require(category in ("bug", "performance", "feature", "question", "feedback", "reroute", "unclear"),
            "unknown classification")
    match = facts["dedupe"]
    require(match in ("already_handled", "duplicate", "possible", "weak", "none"), "unknown match state")
    if match == "already_handled":
        return "skip-repeat", None
    if category not in ("bug", "performance"):
        return "no-ticket", "other"
    if match == "possible" or facts.get("tracker_ready") is not True:
        return "no-ticket", category
    if match == "duplicate":
        return "recurrence-review", category
    if all(facts.get(k) is True for k in ("clearly_broken", "still_live", "compensation_available")):
        return "new-ticket-review", category
    return "no-ticket", category


def trusted_verdict(replies, channel, ts, identity, markers):
    if not isinstance(replies, list) or len(replies) != 1:
        return None
    reply = replies[0]
    if (reply.get("channel") != channel or reply.get("thread_ts") != ts
            or reply.get("user") != identity or reply.get("deleted") or reply.get("edited")
            or not re.fullmatch(r"[0-9]+\.[0-9]{6}", reply.get("ts", ""))
            or int(reply["ts"].replace(".", "")) <= int(ts.replace(".", ""))):
        return None
    text = reply.get("text", "").strip()
    if not text or text.lower().count("[benny:") != 1:
        return None
    last = text.splitlines()[-1]
    for kind in ("bug", "performance", "other"):
        pattern = re.escape(markers[kind])
        if kind != "other":
            pattern += r"(?: tracker=https://\S+)?"
        if re.fullmatch(pattern, last):
            return kind
    return None


def twice(value):
    return type(value) is int and value >= 2


def reproduction(facts):
    if facts.get("existing_fix") is True:
        return "verify-existing-only"
    if facts.get("claimed") is not False or facts.get("existing_fix") is not False:
        return "stop-ownership"
    if facts.get("adapter_ready") is not True or facts.get("feature_mapped") is not True:
        return "blocked-control"
    if not twice(facts.get("baseline_ui_passes")) or facts.get("media_confirmed") is not True:
        return "needs-reproduction"
    if not all(facts.get(k) is True for k in ("rejection_window_clear", "root_cause_proven", "within_budget")):
        return "repro-only"
    if not twice(facts.get("patched_ui_passes")):
        return "bounded-fix-review"
    if not all(facts.get(k) is True for k in ("after_evidence", "checks_passed", "blast_radius_clear",
                                             "diff_reviewed", "no_secrets")):
        return "needs-verification"
    return "draft-review-only"


def preview(config, event):
    channel, ts, identity = source(config, event)
    markers = config["verdict_markers"]
    require(all(markers[k] == f"[benny:{k}]" for k in ("bug", "performance", "other"))
            and markers["tracker_attribute"] == "tracker", "unexpected marker contract")
    ticket, kind = classify(event["triage"])
    verdict = trusted_verdict(event.get("verdicts", []), channel, ts, identity, markers)
    step = "stop-no-trusted-verdict"
    if verdict == kind and verdict in ("bug", "performance"):
        step = reproduction(event["repro"])
    elif verdict == "other":
        step = "stop-other"
    return {"mode": "offline", "writes": 0, "ticket": ticket,
            "suggested_marker": markers[kind] if kind else None, "reproduction": step}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--event", type=Path, default=ROOT / "examples/issue.json")
    parser.add_argument("--config", type=Path, help="Optional external YAML. Always offline.")
    args = parser.parse_args()
    config = yaml.safe_load((args.config or TEMPLATE).read_text("utf8"))
    if not args.config:
        config["slack"].update(source_channel_id="CEXAMPLE", triage_identity_user_id="UEXAMPLE")
    result = preview(config, json.loads(args.event.read_text("utf8")))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, TypeError, AttributeError, yaml.YAMLError):
        sys.exit("Blocked: invalid configuration, event or source parent. No actions taken.")
