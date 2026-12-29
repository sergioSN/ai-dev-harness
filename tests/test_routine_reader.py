"""Synthetic Git inputs for the isolated reader CLI."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ReaderTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.box = self.root / "snapshot"
        self.box.mkdir(mode=0o700)
        self.project = self.root / "project"
        self.project.mkdir()

        def git(*args):
            return subprocess.check_output(
                ["git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid", *args],
                cwd=self.project, env={"PATH": "/usr/bin:/bin", "HOME": temp.name},
            )

        git("init", "-q")
        (self.project / "private-name").write_text("private-content")
        (self.project / "link").symlink_to("private-name")
        git("add", "private-name", "link")
        git("commit", "-qm", "private-message")
        self.sha = git("rev-parse", "HEAD").decode().strip()
        self.commit = self.box / "commit.raw"
        self.tree = self.box / "tree.raw"
        self.commit.write_bytes(git("cat-file", "commit", self.sha))
        self.tree.write_bytes(git("cat-file", "tree", self.sha + "^{tree}"))
        self.policy = self.box / "policy.json"
        self.policy.write_bytes((ROOT / "docs/routine-reader.json").read_bytes())
        self.state = self.box / "state.json"

    def invoke(self, *args, fail=False):
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-S", ROOT / "scripts/routine_reader.py",
             self.box, "demo", self.sha, *args], cwd=self.root, capture_output=True,
            env={"PATH": "/nonexistent", "HOME": str(self.root)}, timeout=5,
        )
        self.assertEqual(result.stderr, b"")
        self.assertEqual(result.returncode, int(fail), result.stdout)
        self.assertNotIn(b"private", result.stdout)
        self.assertNotIn(str(self.root).encode(), result.stdout)
        return json.loads(result.stdout)

    def test_preview_approval_and_completion(self):
        def snapshot():
            return {p: p.read_bytes() for p in self.project.rglob("*") if p.is_file()}

        before = snapshot()
        preview = self.invoke()
        self.assertEqual(preview["status"], "preview")
        self.assertEqual(self.invoke(), preview)
        self.assertEqual(set(p.name for p in self.box.iterdir()), {"policy.json", "commit.raw", "tree.raw"})
        self.invoke("--apply", "0" * 64, fail=True)
        self.assertFalse(self.state.exists())
        result = self.invoke("--apply", preview["id"])
        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["parents"], 0)
        self.assertEqual(result["entries"], 2)
        self.assertEqual(result["links"], 1)
        self.assertEqual((result["actions"], result["retries"]), (2, 0))
        self.assertTrue(0 < result["elapsed_ns"] <= 1_000_000_000)
        self.assertEqual(json.loads(self.state.read_bytes()), result)
        self.invoke("--apply", preview["id"], fail=True)
        self.invoke("--resume", preview["id"], fail=True)
        self.assertEqual(json.loads(self.state.read_bytes()), result)
        self.assertEqual(snapshot(), before)

    def test_pause_resume_only_on_same_approved_snapshot(self):
        key = self.invoke()["id"]
        self.invoke("--resume", key, fail=True)
        paused = self.invoke("--apply", key, "--step")
        self.assertEqual((paused["status"], paused["actions"]), ("paused", 1))
        token = paused["receipt"]
        self.invoke("--resume", key, fail=True)
        original = self.policy.read_bytes()
        self.policy.write_bytes(original + b" ")
        self.invoke("--resume", token, fail=True)
        self.assertEqual(json.loads(self.state.read_bytes()), paused)
        self.policy.write_bytes(original)
        self.tree.write_bytes(self.tree.read_bytes() + b"extra")
        self.invoke("--resume", token, fail=True)
        self.tree.write_bytes(self.tree.read_bytes()[:-5])
        done = self.invoke("--resume", token)
        self.assertEqual(done["actions"], 2)
        self.assertGreater(done["elapsed_ns"], paused["elapsed_ns"])

    def test_corrupt_pending_or_exhausted_state_blocks_resume(self):
        key = self.invoke()["id"]
        paused = self.invoke("--apply", key, "--step")
        token = paused["receipt"]
        for change in ({"parents": 123}, {"elapsed_ns": paused["elapsed_ns"] + 1}, {"status": "pending"}, {"elapsed_ns": 10**9}, {"elapsed_ns": -1},
                       {"actions": True}, {"retries": 1}, {"id": "wrong"}, {"extra": 0}):
            bad = json.dumps({**paused, **change})
            self.state.write_text(bad)
            self.invoke("--resume", token, fail=True)
            self.assertEqual(self.state.read_text(), bad)

    def test_lock_and_unsafe_storage(self):
        key = self.invoke()["id"]
        fd = os.open(self.box, os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            self.invoke("--apply", key, fail=True)
        finally:
            os.close(fd)
        self.box.chmod(0o755)
        self.invoke("--apply", key, fail=True)
        self.box.chmod(0o700)
        self.state.symlink_to(self.project / "private-name")
        self.invoke("--apply", key, fail=True)
        self.assertEqual(self.state.read_text(), "private-content")
        self.state.unlink()
        self.box = self.box.rename(self.project / "snapshot")
        self.invoke("--apply", key, fail=True)
        self.assertFalse((self.box / "state.json").exists())

    def test_unsafe_inputs_and_wrong_pin(self):
        original = self.sha
        self.sha = "0" * 40
        self.invoke(fail=True)
        self.sha = original
        self.tree.unlink()
        self.tree.symlink_to(self.project / "private-name")
        self.invoke(fail=True)
        self.tree.unlink()
        os.mkfifo(self.tree)
        self.invoke(fail=True)
        self.assertFalse(self.state.exists())

    def test_tree_pin_and_input_limit(self):
        self.tree.write_bytes(b"")
        self.assertEqual(self.invoke(fail=True)["reason"], "snapshot")
        self.commit.write_bytes(b"x" * 65537)
        self.assertEqual(self.invoke(fail=True)["reason"], "invalid")
        self.assertFalse(self.state.exists())

    def test_policy_denials_before_execution(self):
        original = self.policy.read_bytes()
        for scope in ("project", "routine"):
            for change in ({"stop": True}, {"allow": {"read": ["git/commit"]}},
                           {"exclude": ["git/tree"]}, {"project_id": "other"}):
                policy = json.loads(original)
                policy[scope].update(change)
                self.policy.write_text(json.dumps(policy))
                self.invoke(fail=True)
        policy = json.loads(original)
        policy["command"] = "private-command"
        self.policy.write_text(json.dumps(policy))
        self.invoke(fail=True)
        self.assertFalse(self.state.exists())

    def test_uncertain_second_action_stays_reserved(self):
        def oid(kind, data):
            return hashlib.sha1(kind + b" " + str(len(data)).encode() + b"\0" + data).hexdigest()

        self.tree.write_bytes(b"malformed")
        tree = oid(b"tree", self.tree.read_bytes())
        self.commit.write_bytes(b"tree " + tree.encode() + self.commit.read_bytes()[45:])
        self.sha = oid(b"commit", self.commit.read_bytes())
        key = self.invoke()["id"]
        self.invoke("--apply", key, fail=True)
        self.assertEqual(json.loads(self.state.read_bytes())["status"], "pending")
        self.invoke("--resume", key, fail=True)
