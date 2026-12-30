"""Offline CLI tests with synthetic skills and disposable projects."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/skill_bundle.py"


class BundleTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.bundle = self.root / "bundle"
        self.payload = self.bundle / "payload"
        self.payload.mkdir(parents=True)
        self.file = self.payload / "SKILL.md"
        self.file.write_text("---\nname: label-check\ndescription: Check sample labels\n---\nCheck spelling.\n")
        (self.payload / "LICENSE").write_text("Synthetic license fixture")
        self.meta = dict(version=1, name="label-check", mode="alternative",
                         source="https://github.com/example/labels", revision="a"*40, license="MIT",
                         files={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in self.payload.iterdir()})

    def cli(self, *args, ok=False, runtime="codex", name="label-check", digest=None, checked=True):
        raw = json.dumps(self.meta).encode()
        (self.bundle / "manifest.json").write_bytes(raw)
        if "--project" in args and runtime:
            args = (*args, "--runtime", runtime)
        if checked and "--apply" in args:
            args = (*args, "--catalog-checked")
        result = subprocess.run([sys.executable, "-B", SCRIPT, self.bundle, name,
                                 digest or hashlib.sha256(raw).hexdigest(), *args],
                                capture_output=True, timeout=5)
        self.assertEqual(result.returncode, 0 if ok else 2, result.stderr)
        self.assertNotIn(str(self.root).encode(), result.stderr)
        return result.stdout

    def test_two_projects(self):
        self.cli(ok=True)
        for root in (self.root / "one", self.root / "two"):
            dest = root / ".agents/skills/label-check"
            keep = ("AGENTS.md", ".harness-lock.json", ".agents/skills/other/SKILL.md")
            for file in keep:
                path = root / file
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes("---\nname: other\ndescription: Descripción\n---\n".encode() if file.endswith("SKILL.md") else b"keep")
            before = {file: (root / file).read_bytes() for file in keep}
            self.cli("--project", root, ok=True)
            self.assertFalse(dest.exists())
            self.cli("--project", root, "--verify")
            self.assertIn(b"installed", self.cli("--project", root, "--apply", ok=True))
            self.assertIn(b"identical", self.cli("--project", root, "--apply", ok=True))
            self.cli("--project", root, "--verify", ok=True)
            (dest / "SKILL.md").write_bytes(b"local")
            self.cli("--project", root, "--apply")
            self.assertEqual((dest / "SKILL.md").read_bytes(), b"local")
            for file in keep:
                self.assertEqual((root / file).read_bytes(), before[file])

    def test_invalid_manifest(self):
        self.cli(name="other")
        self.cli(digest="0"*64)
        for key, value in (("source", "http://example.invalid"), ("revision", "main"),
                           ("license", ""), ("mode", "automatic"), ("version", True),
                           ("command", "anything"), ("files", {"../SKILL.md": "a"*64})):
            original = self.meta
            self.meta = {**original, key: value}
            self.cli()
            self.meta = original

    def test_links_extras_type_size_and_hash(self):
        project = self.root / "linked"
        project.mkdir()
        (project / ".agents").symlink_to(self.payload, target_is_directory=True)
        self.cli("--project", project, "--apply")
        self.assertFalse((self.payload / "skills").exists())
        extra = self.payload / "hook.sh"
        extra.touch()
        self.cli()
        extra.unlink()
        self.file.write_text("wrong")
        self.cli()
        self.file.write_bytes(b"x"*262145)
        self.cli()
        self.file.unlink()
        self.file.symlink_to(self.payload / "LICENSE")
        self.cli()
        self.file.unlink()
        self.file.mkdir()
        self.cli()

    def test_rejects_reserved_names_and_front_matter_mismatch(self):
        for name in ("tdd", "hallmark", "retro", "impeccable", "../escape"):
            self.meta["name"] = name
            self.file.write_text(f"---\nname: {name}\ndescription: Demo\n---\nDemo\n")
            self.meta["files"]["SKILL.md"] = hashlib.sha256(self.file.read_bytes()).hexdigest()
            self.cli(name=name)
        self.meta["name"] = "label-check"
        self.cli()  # Front matter still disagrees.

    def test_destination_links_and_unexpected_files(self):
        project = self.root / "project"
        skills = project / ".agents/skills"
        skills.mkdir(parents=True)
        dest = skills / "label-check"
        dest.symlink_to(self.payload, target_is_directory=True)
        self.cli("--project", project, "--apply")
        dest.unlink()
        self.cli("--project", project, "--apply", ok=True)
        (dest / "extra.md").touch()
        self.cli("--project", project, "--verify")
        self.cli("--project", project, "--apply")
        self.assertTrue((dest / "extra.md").exists())

    def test_failed_publish_rolls_back_new_directories(self):
        from unittest.mock import patch
        with patch.object(sys, "path", [str(SCRIPT.parent), *sys.path]):
            import skill_bundle
        project = self.root / "project"
        project.mkdir()
        with patch.object(Path, "rename", side_effect=OSError("synthetic failure")):
            with self.assertRaises(OSError):
                skill_bundle.install(project, "label-check", {"SKILL.md": b"text"}, True, False, "codex", checked=True)
        self.assertEqual(list(project.iterdir()), [])

    def test_runtime_selection(self):
        project = self.root / "project"
        project.mkdir()
        self.cli("--project", project, "--apply", runtime=None)
        self.cli("--project", project, "--apply", runtime="openchamber")
        self.cli("--project", project, "--apply", runtime="opencode", ok=True)
        self.assertTrue((project / ".opencode/skills/label-check/SKILL.md").is_file())
        self.assertFalse((project / ".agents").exists())

    def test_disjoint_roots(self):
        for project in (self.root, self.bundle, self.payload):
            self.cli("--project", project, "--apply")
            self.assertFalse((project / ".agents").exists())
            self.cli(ok=True)

    def test_ambiguous_front_matter_even_with_reviewed_hash(self):
        for description in ("Test: second", "Test # comment", "null", "ON", " ", "&ref example",
                            "*ref", "!tag value", "|", "123", "Test\tvalue", "Test\x7fvalue",
                            *("Test" + sep + "hooks: hidden" for sep in
                              ("\r", "\n", "\x85", "\u2028", "\u2029", "\x0b", "\x0c"))):
            with self.subTest(description=description):
                raw = f"---\nname: label-check\ndescription: {description}\n---\nBody\n".encode()
                self.file.write_bytes(raw)
                self.meta["files"]["SKILL.md"] = hashlib.sha256(raw).hexdigest()
                self.cli()

    def test_scope_conflicts_and_catalog_precondition(self):
        for runtime, other in (("codex", ".opencode"), ("opencode", ".agents")):
            root = self.root / runtime
            root.mkdir()
            args = ("--project", root, "--apply")
            self.cli(*args, runtime=runtime, checked=False)
            self.assertEqual(list(root.iterdir()), [])
            skills = root / other / "skills"
            skills.mkdir(parents=True)
            (skills / "alias").symlink_to(self.payload, target_is_directory=True)
            self.cli(*args, runtime=runtime)
            (skills / "alias").unlink()
            import shutil
            dest = shutil.copytree(self.payload, skills / "label-check")
            self.cli(*args, runtime=runtime)  # Even identical bytes would duplicate the name.
            (dest / "LICENSE").write_text("different")
            self.cli(*args, runtime=runtime)
            dest.rename(skills / "alias")
            self.cli(*args, runtime=runtime)
            self.cli("--project", root, runtime=runtime)
            self.assertEqual(list(root.iterdir()), [root / other])

    def test_other_scope_is_checked_even_on_verify(self):
        root = self.root / "both"
        root.mkdir()
        self.cli("--project", root, "--apply", ok=True)
        alias = root / ".opencode/skills/nested/alias"
        alias.mkdir(parents=True)
        (alias / "SKILL.md").write_bytes(self.file.read_bytes())
        for flag in ("--apply", "--verify"):
            self.cli("--project", root, flag)

    def test_inaccessible_other_scope_is_not_absent(self):
        from unittest.mock import patch
        with patch.object(sys, "path", [str(SCRIPT.parent), *sys.path]):
            import skill_bundle
        root = self.root / "project"
        root.mkdir()
        original = Path.lstat

        def inaccessible(path):
            if path == denied:
                raise PermissionError()
            return original(path)

        denied = root / ".opencode"
        with patch.object(Path, "lstat", inaccessible):
            with self.assertRaises(PermissionError):
                skill_bundle.install(root, "label-check", {}, True, False, "codex", checked=True)
        self.assertEqual(list(root.iterdir()), [])

        denied = root / ".opencode/skills/hidden"
        denied.mkdir(parents=True)
        with patch.object(Path, "lstat", inaccessible):
            with self.assertRaises(PermissionError):
                skill_bundle.install(root, "label-check", {}, True, False, "codex", checked=True)
        self.assertFalse((root / ".agents").exists())
