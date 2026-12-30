"""Offline CLI tests using synthetic evidence only."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent


def fixture(name="embed"):
    return json.loads((ROOT / "examples" / (name + ".json")).read_bytes())


def bind(record):
    raw = json.dumps(record["output"], sort_keys=True, separators=(",", ":")).encode()
    record["validator"]["output_sha256"] = hashlib.sha256(raw).hexdigest()


class PairTests(unittest.TestCase):
    def check(self, value, code=0, *args):
        raw = value if isinstance(value, bytes) else json.dumps(value).encode()
        result = subprocess.run([sys.executable, "-B", ROOT / "pairs.py", *args],
                                input=raw, capture_output=True, timeout=5)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(result.returncode, code, result.stdout)
        self.assertNotIn(b"private", result.stdout)
        return json.loads(result.stdout)

    def test_outputs_are_scored_independently(self):
        pair = fixture()
        self.assertEqual(self.check(pair)["delta"], "improved")
        pair["without"]["output"] = pair["with"]["output"].copy()
        self.assertEqual(self.check(pair)["delta"], "unchanged")
        pair["with"]["output"]["src"] = "https://example.invalid.evil"
        self.check(pair, 2)
        bind(pair["with"])
        self.assertEqual(self.check(pair, 1)["delta"], "regressed")
        pair["without"]["output"] = {}
        self.assertEqual(self.check(pair, 1)["delta"], "unchanged")

    def test_negative_and_baseline_contamination(self):
        self.check(fixture("no-trigger"))
        for case, side in (("no-trigger", "with"), ("embed", "without")):
            pair = fixture(case)
            pair[side]["native_activation"]["state"] = "yes"
            self.check(pair, 1)
            pair = fixture(case)
            pair[side]["validator"].update(state="pass", exit_code=0)
            bind(pair[side])
            self.check(pair, 1)
        pair = fixture("no-trigger")
        pair["with"]["output"]["total"] = True
        self.check(pair, 1)

    def test_validator_execution_is_independent_of_output(self):
        for state, status, code in (("not_run", None, 1), ("unknown", None, 3),
                                    ("fail", 1, 1), ("pass", False, 2), ("pass", 1, 2)):
            pair = fixture()
            pair["with"]["validator"].update(state=state, exit_code=status)
            if status is None:
                pair["with"]["validator"]["output_sha256"] = None
            result = self.check(pair, code)
            if code != 2:
                self.assertEqual(result["with"]["validator_state"], state)
        pair = fixture()
        pair["with"]["validator"]["name"] = "private"
        self.check(pair, 2)

    def test_missing_evidence_never_passes(self):
        pair = fixture()
        pair["with"]["native_activation"]["state"] = "unknown"
        self.check(pair, 3)
        pair["with"]["validator"]["evidence"] = " "
        self.check(pair, 2)
        pair = fixture()
        pair["without"]["output"] = None
        self.assertEqual(self.check(pair, 3)["delta"], "unknown")
        pair["with"]["output"] = {}
        bind(pair["with"])
        self.check(pair, 1)

    def test_mismatches_and_invalid_records(self):
        for key, value in (("client", "other"), ("project_sha", "c"*40),
                           ("harness_revision", "c"*40), ("task", "other"),
                           ("skill_revision", "main"), ("command", "private")):
            pair = fixture()
            pair["with"][key] = value
            self.check(pair, 2)
        self.check(b'{"private":', 2)
        self.check(json.dumps(fixture()).replace('"version": 1', '"version": 2, "version": 1').encode(), 2)
        self.check(b"x" * 65537, 2)

    def test_catalog_is_declarative_and_project_only(self):
        original = json.loads((ROOT / "catalog.json").read_bytes())
        self.check(original, 0, "--catalog")
        for key, value in (("revision", "latest"), ("scope", "global"),
                           ("source", "https://github.com.evil/foo/bar"),
                           ("license", ""), ("permissions", ["shell"]),
                           ("validator", "../private"), ("install", True)):
            data = json.loads(json.dumps(original))
            data["apps-embed-sdk"][key] = value
            self.check(data, 2, "--catalog")

    def test_unusable_outputs_and_unobserved_baseline(self):
        pair = fixture()
        pair["without"]["output"] = False
        self.check(pair, 2)
        pair = fixture()
        pair["without"]["validator"]["state"] = "unknown"
        self.check(pair, 3)
        pair = fixture("no-trigger")
        pair["with"]["output"]["total"] = 7.0
        self.check(pair, 1)
        pair["with"]["output"]["total"] = 7
        pair["without"]["native_activation"]["state"] = "unknown"
        self.check(pair, 3)
        self.check({}, 2, "--catalog")

    def test_hallmark_catalog_and_documented_selection(self):
        data = json.loads((ROOT / "catalog.json").read_bytes())
        self.check(data, 0, "--catalog")
        entry = data["hallmark"]
        self.assertEqual(entry["license"], "MIT")
        self.assertEqual(entry["source"], "https://github.com/Nutlope/hallmark")
        self.assertEqual(entry["validator"], "skills/hallmark/scripts/sloplint.mjs")
        self.assertFalse((ROOT.parent / "skills/hallmark").exists())
        base = f'{entry["source"]}/tree/{entry["revision"]}/skills/hallmark'
        for guide in ("NOTES.md", "NOTAS.md"):
            text = (ROOT.parent / guide).read_text()
            self.assertIn(f"({base})", text)
            self.assertIn(f"({base}/references/themes)", text)
            self.assertIn("DESIGN.md", text)
            for task, expected in (("new-page", "hallmark"), ("audit", "hallmark audit"),
                                   ("redesign", "hallmark redesign"), ("small-edit", "none")):
                rows = [line for line in text.splitlines() if line.startswith(f"| `{task}` |")]
                self.assertEqual(len(rows), 1)
                self.assertTrue(rows[0].endswith(f"| `{expected}` |"), rows[0])
