"""Exercise the offline routine policy through its public CLI."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/routine_policy.py"


def sample():
    return json.loads((ROOT / "docs/routine-policy.json").read_text())


class RoutinePolicyTests(unittest.TestCase):
    def check(self, data, reason="within_limits", code=0):
        payload = data if isinstance(data, bytes) else json.dumps(data).encode()
        with TemporaryDirectory() as cwd:
            result = subprocess.run([sys.executable, "-I", "-B", CLI], input=payload,
                                    cwd=cwd, capture_output=True, timeout=5)
            self.assertEqual(list(Path(cwd).iterdir()), [])
        self.assertEqual(result.stderr, b"")
        self.assertEqual(result.returncode, code)
        self.assertEqual(json.loads(result.stdout), {
            "version": 1, "decision": "deny" if code else "allow", "reason": reason,
        })

    def test_documented_example_and_mode_boundaries(self):
        self.check(sample())
        modes = ("inspect", "plan", "workspace", "publish")
        for scope in ("routine", "project"):
            for level, mode in enumerate(modes):
                for required, op in enumerate(("read", "plan", "edit", "open_pr")):
                    with self.subTest(scope=scope, mode=mode, operation=op):
                        data = sample()
                        for name in ("routine", "project"):
                            data[name].update(mode="publish", allow={op: ["demo/src"]})
                        data[scope]["mode"] = mode
                        data["action"]["operation"] = op
                        if level >= required:
                            self.check(data)
                        else:
                            self.check(data, "mode", 1)

    def test_exact_grants_and_exclusions_in_either_scope(self):
        for scope in ("routine", "project"):
            for change, reason in [
                ({"project_id": "other"}, "project"),
                ({"allow": {}}, "grant"),
                ({"allow": {"edit": ["demo"], "read": ["demo/src"]}}, "grant"),
                ({"exclude": ["demo"]}, "excluded"),
                ({"exclude": ["demo/src"]}, "excluded"),
            ]:
                data = sample()
                data[scope].update(change)
                self.check(data, reason, 1)
            data = sample()
            data[scope]["exclude"] = ["demo/s"]
            self.check(data)

    def test_publish_never_implies_an_external_grant(self):
        data = sample()
        for scope in ("routine", "project"):
            data[scope].update(mode="publish", allow={"open_pr": ["demo/pulls"]})
        data["action"].update(operation="open_pr", destination="demo/pulls")
        self.check(data)
        for op in ("deploy", "spend", "database", "send", "push", "run"):
            data["action"]["operation"] = op
            self.check(data, "unsupported", 1)

    def test_publish_requires_an_exact_grant_and_separate_cost_ceiling(self):
        data = sample()
        data["action"].update(operation="open_pr", destination="demo/pulls")
        for scope in ("routine", "project"):
            data[scope]["mode"] = "publish"
        self.check(data, "grant", 1)
        data["routine"]["allow"]["open_pr"] = ["demo/pulls"]
        data["project"]["allow"]["open_pr"] = ["demo/pulls/archive"]
        self.check(data, "grant", 1)
        data["project"]["allow"]["open_pr"] = ["demo/pulls"]
        data["action"]["cost_bound_cents"] = 1
        self.check(data, "budget", 1)
        data["action"].update(cost_bound_cents=0, project_id="other")
        self.check(data, "project", 1)

    def test_duplicate_fields_size_and_version(self):
        raw = json.dumps(sample()).encode()
        self.check(raw.replace(b'"stop": false', b'"stop": true, "stop": false'), "invalid", 2)
        self.check(raw + b" " * 65536, "invalid", 2)
        for version in (True, 1.0, 2):
            data = sample()
            data["version"] = version
            self.check(data, "invalid", 2)

    def test_cumulative_caps_include_this_attempt(self):
        for scope in ("routine", "project"):
            data = sample()
            for name in ("routine", "project"):
                data[name].update(budget_cents=10, spent_cents=7, max_retries=2, retries=1)
            data["action"].update(cost_bound_cents=3, retry=True)
            self.check(data)
            data[scope]["spent_cents"] = 8
            self.check(data, "budget", 1)
            data[scope].update(spent_cents=7, retries=2)
            self.check(data, "retries", 1)
            data["action"]["retry"] = False
            self.check(data)
            data[scope]["retries"] = 3
            self.check(data, "retries", 1)

    def test_stop_and_unknown_cost(self):
        data = sample()
        data["action"]["cost_bound_cents"] = None
        self.check(data, "unknown_cost", 1)
        data["action"]["cost_bound_cents"] = 1
        self.check(data, "budget", 1)
        for scope in ("routine", "project"):
            data = sample()
            data[scope]["stop"] = True
            self.check(data, "stopped", 1)

    def test_invalid_inputs_fail_closed_without_echoing_values(self):
        for payload in (b"private", b"[]", b'{"version":1,"version":1}', b"NaN"):
            self.check(payload, "invalid", 2)
        for scope, key, value in [
            ("routine", "budget_cents", True), ("project", "spent_cents", -1),
            ("routine", "retries", 1.5), ("project", "stop", 0),
            ("action", "retry", "false"), ("action", "cost_bound_cents", -1),
            ("action", "command", "private"), ("project", "allow", {"edit": ["*"]}),
            ("project", "allow", {"run": ["demo/src"]}), ("routine", "exclude", None),
        ]:
            data = sample()
            data[scope][key] = value
            self.check(data, "invalid", 2)
        for path in ("", "demo/../src", "/demo/src", "demo//src", "demo%2fsrc", "demo/*"):
            data = sample()
            data["action"]["destination"] = path
            self.check(data, "invalid", 2)
        data = sample()
        del data["routine"]["spent_cents"]
        self.check(data, "invalid", 2)


if __name__ == "__main__":
    unittest.main()
