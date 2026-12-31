"""Offline catalog checks against disposable Git commits and an empty home."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = "scripts/skill_catalog.py"
GUIDANCE = "catalog/guidance.json"
EVALS = "evals/catalog.json"
EXAMPLE = "docs/writing-for-agents.json"
CORE = {"ship-change", "code-review", "codebase-design", "verification", "diagnosing-bugs", "tdd"}


class CatalogTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name) / "home"
        self.home.mkdir()
        self.root = Path(tmp.name) / "test checkout"
        self.root.mkdir()
        self.env = dict(HOME=str(self.home), PATH="/usr/bin:/bin", GIT_CONFIG_NOSYSTEM="1",
                        GIT_ALLOW_PROTOCOL="", GIT_TERMINAL_PROMPT="0")
        self.git("init", "-q", "--template=")
        for file in (CLI, GUIDANCE, EVALS, EXAMPLE, "LICENSE", "scripts/harness_profile.py",
                     "scripts/skill_bundle.py", "scripts/routine_policy.py"):
            path = self.root / file
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / file, path)
        for name in CORE:
            path = self.root / "skills" / name / "SKILL.md"
            path.parent.mkdir(parents=True)
            path.write_text(f"---\nname: {name}\ndescription: Example.\n---\n")
        self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, env=self.env).decode().strip()

    def commit(self):
        self.git("add", "catalog", "docs", "evals", "skills", "scripts", "LICENSE")
        self.git("-c", "user.name=Example", "-c", "user.email=test@example.invalid",
                 "commit", "-qm", "test(catalog): create a synthetic fixture")
        self.rev = self.git("rev-parse", "HEAD")

    def run_cli(self, *args, data=b"", ok=True):
        result = subprocess.run([sys.executable, "-B", self.root / CLI, *args], input=data,
                                cwd=self.home, env=self.env, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0 if ok else 2, result.stderr)
        if not ok:
            self.assertEqual(result.stdout, b"")
            error = b"Catalog rejected. Check the reviewed HEAD, metadata and snapshot.\n"
            self.assertEqual(result.stderr, error)
        return result.stdout

    def test_export(self):
        raw = self.run_cli()
        self.assertEqual(raw, self.run_cli("--revision", self.rev))
        data = json.loads(raw)
        self.assertEqual(data["schemaVersion"], 1)
        self.assertEqual(data["revision"], self.rev)
        entries = {r["key"]: r for r in data["entries"]}
        self.assertEqual(len(entries), len(data["entries"]))
        self.assertEqual(list(entries), sorted(entries))
        core = {e["id"] for e in entries.values() if e["scope"] == "harness"}
        self.assertEqual(core, CORE)
        for key, entry in entries.items():
            with self.subTest(key=key):
                self.assertEqual(key.split("/")[1], entry["id"])
                for field in ("category", "purpose", "when", "avoid", "example", "permissions"):
                    self.assertTrue(entry[field])
                for other in entry["complements"] + entry["incompatible"]:
                    self.assertIn(other, entries)
                    self.assertNotEqual(other, key)
                if key.startswith("harness/"):
                    self.assertEqual(entry["revision"], self.rev)
                    self.assertEqual(entry["source"], "https://github.com/sergioSN/ai-dev-harness")
                    self.assertEqual(entry["license"], "MIT")
                    self.assertEqual(entry["path"], f"skills/{entry['id']}/SKILL.md")
                else:
                    self.assertEqual(entry["scope"], "project-opt-in")
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(list(self.home.iterdir()), [])

    def test_pins_and_operation_boundaries(self):
        entries = {r["key"]: r for r in json.loads(self.run_cli())["entries"]}
        for name, pin in json.loads((self.root / EVALS).read_bytes()).items():
            row = entries[f"hallmark/{name}" if name == "hallmark" else f"onlyoffice/{name}"]
            for field in ("source", "revision", "license", "scope"):
                self.assertEqual(row[field], pin[field])
            self.assertNotIn("validator", row)
            self.assertNotIn("read-synthetic-output", row["permissions"])
        writing = entries["pocock/writing-for-agents"]
        example = json.loads((self.root / EXAMPLE).read_bytes())
        for field in ("source", "revision", "license"):
            self.assertEqual(writing[field], example[field])
        self.assertEqual(writing["path"], "skills/productivity/writing-for-agents/SKILL.md")
        self.assertEqual(writing["bundle"], "unverified")
        self.assertEqual(entries["hallmark/hallmark"]["bundle"], "incompatible")
        design = entries["impeccable/impeccable"]
        self.assertEqual(design["source"], "https://github.com/pbakaus/impeccable")
        self.assertEqual(design["revision"], "98b3a9d307d5e2477bac5fba66b557c8728bf3ad")
        self.assertEqual(design["license"], "Apache-2.0")
        self.assertEqual(design["bundle"], "incompatible")
        self.assertEqual(entries["onlyoffice/apps-plugin-sdk"]["clients"]["opencode"], "unverified")
        self.assertEqual(entries["harness/tdd"]["incompatible"], ["pocock/tdd"])
        self.assertEqual(entries["pocock/tdd"]["incompatible"], ["harness/tdd"])
        self.assertEqual(entries["pocock/tdd"]["bundle"], "incompatible")
        self.assertEqual(entries["harness/tdd"]["bundle"], "not-applicable")
        self.assertEqual(len(entries), 20)
        for row in entries.values():
            self.assertTrue(set(row["clients"].values()) <= {"documented", "unverified"})
            self.assertTrue(row.keys().isdisjoint({"installed", "active", "selected", "activation"}))

    def test_inventory_drift(self):
        path = self.root / "skills/tdd/SKILL.md"
        original = path.read_text()
        for text in (original.replace("tdd", "wrong"), original.replace("description", "name"),
                     original.replace("description:", '"name": other\ndescription:'),
                     original.replace("description:", "name : other\ndescription:"),
                     original.replace("Example.\n---", "Example.---")):
            with self.subTest(header=text):
                path.write_text(text)
                self.commit()
                self.run_cli(ok=False)
        path.rename(path.with_name("other.md"))
        self.commit()
        self.run_cli(ok=False)
        path.write_text(original)
        extra = self.root / "skills/extra/SKILL.md"
        extra.parent.mkdir()
        extra.write_text(original.replace("tdd", "extra"))
        self.commit()
        self.run_cli(ok=False)

    def test_invalid_sources_and_guidance(self):
        for file, edit in (
            (EVALS, lambda d: d["hallmark"].update(revision="a" * 40)),
            (EXAMPLE, lambda d: d.update(license="unknown")),
            (GUIDANCE, lambda d: d.update(guidanceVersion=True)),
            (GUIDANCE, lambda d: d["sources"]["onlyoffice"].update(revision="main")),
            (GUIDANCE, lambda d: d["sources"]["pocock"].update(source="https://example.invalid")),
            (GUIDANCE, lambda d: d["sources"]["hallmark"].update(clients=["unknown"])),
            (GUIDANCE, lambda d: d["entries"]["pocock/tdd"].update(path="../tdd/SKILL.md")),
            (GUIDANCE, lambda d: d["entries"]["harness/tdd"].update(complements=["harness/tdd"])),
            (GUIDANCE, lambda d: d["entries"]["harness/tdd"].update(complements=["pocock/tdd"])),
            (GUIDANCE, lambda d: d["entries"]["harness/verification"].update(
                complements=["pocock/tdd", "harness/tdd"])),
            (GUIDANCE, lambda d: d["entries"]["harness/tdd"].update(complements=["harness/unknown"])),
            (GUIDANCE, lambda d: d["entries"]["harness/tdd"].update(permissions=["all"])),
            (GUIDANCE, lambda d: d["entries"]["harness/tdd"].update(avoid="  ")),
            (GUIDANCE, lambda d: d["entries"]["harness/tdd"].update(installed=True)),
            (GUIDANCE, lambda d: d["entries"].pop("onlyoffice/apps-embed-sdk")),
            (GUIDANCE, lambda d: d["entries"].pop("harness/tdd")),
        ):
            with self.subTest(file=file, line=edit.__code__.co_firstlineno):
                data = json.loads((ROOT / file).read_bytes())
                edit(data)
                path = self.root / file
                path.write_text(json.dumps(data))
                self.commit()
                self.run_cli(ok=False)
                path.write_bytes((ROOT / file).read_bytes())

    def test_duplicate_key_in_source(self):
        path = self.root / GUIDANCE
        path.write_text(path.read_text().replace('"entries":', '"entries": {}, "entries":', 1))
        self.commit()
        self.run_cli(ok=False)

    def test_windows_line_endings(self):
        path = self.root / CLI
        path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        self.assertEqual(json.loads(self.run_cli())["revision"], self.rev)

    def test_uncommitted_producer(self):
        path = self.root / CLI
        path.write_text(path.read_text() + "\n# local edit\n")
        self.run_cli(ok=False)

    def test_check_needs_separately_trusted_head(self):
        raw = self.run_cli()
        reformatted = json.dumps(json.loads(raw), separators=(",", ":")).encode()
        self.assertEqual(self.run_cli("--check", "--revision", self.rev, data=reformatted), b"")
        self.run_cli("--check", data=raw, ok=False)
        self.run_cli("--check", "--revision", self.rev, "--revision", self.rev, data=raw, ok=False)
        for bad in ("HEAD", self.rev[:12], self.rev.upper(), "0" * 40, "", "e" * 40):
            with self.subTest(bad=bad):
                self.run_cli("--check", "--revision", bad, data=raw, ok=False)
                self.run_cli("--revision", bad, ok=False)
        previous = self.rev
        (self.root / "docs/change.md").write_text("A documentation-only commit.\n")
        self.commit()
        self.run_cli("--check", "--revision", self.rev, data=raw, ok=False)
        self.run_cli("--check", "--revision", previous, data=raw, ok=False)
        self.assertEqual(json.loads(self.run_cli())["revision"], self.rev)

    def test_reject_snapshot_changes(self):
        raw = self.run_cli()
        for edit in (
            lambda d: d.update(schemaVersion=2),
            lambda d: d.update(schemaVersion=True),
            lambda d: d.update(schemaVersion=1.0),
            lambda d: d.update(revision="e" * 40),
            lambda d: d["entries"].append(d["entries"][0]),
            lambda d: d["entries"].pop(),
            lambda d: d["entries"][0].update(source="https://example.invalid"),
            lambda d: d["entries"][0].update(revision="e" * 40),
            lambda d: d["entries"][0].update(bundle="compatible"),
            lambda d: d["entries"][0].update(activation=True),
            lambda d: d["entries"][0]["clients"].update(codex="absent"),
            lambda d: d["entries"][0].update(example="Something else"),
        ):
            with self.subTest(line=edit.__code__.co_firstlineno):
                data = json.loads(raw)
                edit(data)
                changed = json.dumps(data).encode()
                self.run_cli("--check", "--revision", self.rev, data=changed, ok=False)

    def test_reject_malformed_snapshot(self):
        raw = self.run_cli()
        for data in (b"", b"\xff", b"[" * 4000, raw + raw, b" " * 65536 + raw,
                     raw.replace(b'"schemaVersion":', b'"schemaVersion": 1, "schemaVersion":', 1),
                     raw.replace(b'"id":', b'"id": "duplicate", "id":', 1)):
            self.run_cli("--check", "--revision", self.rev, data=data, ok=False)
