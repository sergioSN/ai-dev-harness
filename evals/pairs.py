"""Compare redacted observations. No catalog entry is executable."""
import hashlib
import json
from pathlib import Path
import re
import sys

from score import combine, compare, observation, require_text

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "scripts"))
from routine_policy import MAX_BYTES, fields, identifier, require, unique_object


def embed(output):
    return output == {"container": "panel", "frameId": "panel", "src": "https://example.invalid"}


def no_trigger(output):
    return output == {"total": 7} and type(output["total"]) is int


# Only reviewed code selects a predicate and expected activation.
CASES = {
    "embed": ("apps-embed-sdk", True, embed),
    "no-trigger": ("apps-embed-sdk", False, no_trigger),
}


def load(raw):
    require(len(raw) <= MAX_BYTES)
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
                      parse_constant=lambda _: require(False))


def pin(value):
    require(isinstance(value, str) and re.fullmatch("[0-9a-f]{40}", value))


def catalog(data):
    require(isinstance(data, dict) and data)
    for skill, entry in data.items():
        identifier(skill)
        fields(entry, "project_type source revision license scope permissions validator")
        identifier(entry["project_type"])
        pin(entry["revision"])
        source = require_text(entry["source"], "source")
        require(re.fullmatch(r"https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9_-]+", source))
        require(entry["license"] in ("Apache-2.0", "MIT", "BSD-3-Clause"))
        require(entry["scope"] == "project-opt-in")
        require(entry["permissions"] == ["read-synthetic-output"])
        path = require_text(entry["validator"], "validator")
        require(re.fullmatch(rf"skills/{skill}/scripts/[a-z0-9_-]+\.(mjs|py)", path))
    return data


def validator_result(event, entry, expected, output):
    fields(event, "name state exit_code evidence output_sha256")
    require(event["name"] == entry["validator"])
    require_text(event["evidence"], "evidence")
    state, code = event["state"], event["exit_code"]
    if state in ("not_run", "unknown"):
        require(code is None and event["output_sha256"] is None)
        if state == "unknown":
            return "pending"
        return "fail" if expected else "pass"
    require(state in ("pass", "fail") and type(code) is int and (code == 0) == (state == "pass"))
    require(output is not None)
    raw = json.dumps(output, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    require(event["output_sha256"] == hashlib.sha256(raw).hexdigest())
    return state if expected else "fail"


def assess(record, entry, enabled, trigger, predicate):
    fields(record, "client project_sha harness_revision task skill_revision native_activation validator output")
    require_text(record["client"], "client")
    pin(record["project_sha"])
    pin(record["harness_revision"])
    require(record["skill_revision"] == (entry["revision"] if enabled else None))
    fields(record["native_activation"], "state evidence")
    expected = enabled and trigger
    activation = compare(observation(record, "native_activation"), "yes" if expected else "no")
    event, output = record["validator"], record["output"]
    require(output is None or isinstance(output, dict))
    return {
        "activation": activation,
        "validator": validator_result(event, entry, expected, output),
        "validator_state": event["state"],
        "output": "pending" if output is None else "pass" if predicate(output) else "fail",
    }


def evaluate(pair):
    fields(pair, "version case without with")
    require(type(pair["version"]) is int and pair["version"] == 1)
    case = pair["case"]
    require(isinstance(case, str) and case in CASES)
    skill, trigger, predicate = CASES[case]
    entry = catalog(load((ROOT / "catalog.json").read_bytes()))[skill]
    results = {}
    for side in ("without", "with"):
        results[side] = assess(pair[side], entry, side == "with", trigger, predicate)
        require(pair[side]["task"] == case)
    for key in ("client", "project_sha", "harness_revision"):
        require(pair["without"][key] == pair["with"][key])
    before, after = results["without"]["output"], results["with"]["output"]
    if "pending" in (before, after):
        delta = "unknown"
    elif before == after:
        delta = "unchanged"
    else:
        delta = "improved" if after == "pass" else "regressed"
    checks = [arm[key] for arm in results.values() for key in ("activation", "validator")]
    # A failed baseline can be useful evidence. Missing baseline output cannot.
    checks.extend([after, "pending" if before == "pending" else "pass"])
    return {"version": 1, **results, "delta": delta, "status": combine(checks)}


def main():
    try:
        data = load(sys.stdin.buffer.read(MAX_BYTES + 1))
        if sys.argv[1:] == ["--catalog"]:
            result = {"version": 1, "entries": len(catalog(data)), "status": "pass"}
        else:
            require(len(sys.argv) == 1)
            result = evaluate(data)
    except (ValueError, KeyError, OSError, RecursionError):
        result = {"version": 1, "status": "invalid"}
    print(json.dumps(result, sort_keys=True))
    return {"pass": 0, "fail": 1, "invalid": 2, "pending": 3}[result["status"]]


if __name__ == "__main__":
    sys.exit(main())
