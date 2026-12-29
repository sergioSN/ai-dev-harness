"""Evaluate one host-supplied JSON document offline. See docs/routine-policy.md."""
import json
import re
import sys


MODES = ("inspect", "plan", "workspace", "publish")
MINIMUM = {"read": "inspect", "plan": "plan", "edit": "workspace", "open_pr": "publish"}
MAX_BYTES = 65536


def require(condition):
    if not condition:
        raise ValueError("invalid")


def unique_object(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


def fields(obj, names):
    require(isinstance(obj, dict) and set(obj) == set(names.split()))


def counter(value):
    require(type(value) is int and value >= 0)


def identifier(value):
    require(isinstance(value, str) and re.fullmatch(r"[a-z0-9][a-z0-9_-]*", value))


def destination(value):
    require(isinstance(value, str))
    for part in value.split("/"):
        identifier(part)


def destinations(values):
    require(isinstance(values, list))
    for value in values:
        destination(value)


def validate_scope(scope):
    fields(scope, "project_id mode allow exclude budget_cents spent_cents max_retries retries stop")
    identifier(scope["project_id"])
    require(scope["mode"] in MODES and type(scope["stop"]) is bool)
    require(isinstance(scope["allow"], dict))
    for op, targets in scope["allow"].items():
        require(op in MINIMUM)
        destinations(targets)
    destinations(scope["exclude"])
    for key in ("budget_cents", "spent_cents", "max_retries", "retries"):
        counter(scope[key])


def evaluate(document):
    fields(document, "version routine project action")
    require(type(document["version"]) is int and document["version"] == 1)
    scopes = document["routine"], document["project"]
    for scope in scopes:
        validate_scope(scope)
    action = document["action"]
    fields(action, "project_id operation destination cost_bound_cents retry")
    identifier(action["project_id"])
    op, target = action["operation"], action["destination"]
    identifier(op)
    destination(target)
    require(type(action["retry"]) is bool)
    bound = action["cost_bound_cents"]
    if bound is not None:
        counter(bound)

    if op not in MINIMUM:
        return "unsupported"
    if bound is None:
        return "unknown_cost"
    for scope in scopes:
        if scope["stop"]:
            return "stopped"
        if scope["project_id"] != action["project_id"]:
            return "project"
        if MODES.index(scope["mode"]) < MODES.index(MINIMUM[op]):
            return "mode"
        if any(target == item or target.startswith(item + "/") for item in scope["exclude"]):
            return "excluded"
        if target not in scope["allow"].get(op, []):
            return "grant"
        if scope["spent_cents"] + bound > scope["budget_cents"]:
            return "budget"
        if scope["retries"] + int(action["retry"]) > scope["max_retries"]:
            return "retries"
    return "within_limits"


def main():
    try:
        raw = sys.stdin.buffer.read(MAX_BYTES + 1)
        require(len(raw) <= MAX_BYTES and len(sys.argv) == 1)
        reason = evaluate(json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object))
    except (ValueError, RecursionError, OSError):
        reason = "invalid"
    allowed = reason == "within_limits"
    print(json.dumps({"version": 1, "decision": "allow" if allowed else "deny", "reason": reason}))
    return 2 if reason == "invalid" else int(not allowed)


if __name__ == "__main__":
    sys.exit(main())
