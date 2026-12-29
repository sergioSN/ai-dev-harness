"""Inspect staged Git objects only. See docs/routine-reader.md."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import stat
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from routine_policy import MAX_BYTES, evaluate, fields, require, unique_object


LIMIT_NS = 1_000_000_000
INPUTS = {"policy.json", "commit.raw", "tree.raw"}


class Stop(Exception):
    pass


def timeout(*_):
    raise Stop("timeout")


def read_file(directory, name):
    require(stat.S_ISREG(os.stat(name, dir_fd=directory, follow_symlinks=False).st_mode))
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    with os.fdopen(fd, "rb") as source:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == os.getuid())
        data = source.read(MAX_BYTES + 1)
        require(len(data) == info.st_size <= MAX_BYTES)
        return data


def save(directory, state):
    fd = os.open("pending.tmp", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=directory)
    with os.fdopen(fd, "w") as out:
        json.dump(state, out)
        out.flush()
        os.fsync(fd)
    os.replace("pending.tmp", "state.json", src_dir_fd=directory, dst_dir_fd=directory)
    os.fsync(directory)


def oid(kind, data):
    header = kind + b" " + str(len(data)).encode() + b"\0"
    return hashlib.sha1(header + data).hexdigest()


def snapshot(directory, project, revision):
    raw = read_file(directory, "policy.json")
    policy = json.loads(raw.decode(), object_pairs_hook=unique_object)
    fields(policy, "version routine project")
    for target in ("git/commit", "git/tree"):
        action = dict(project_id=project, operation="read", destination=target,
                      cost_bound_cents=0, retry=False)
        if evaluate({**policy, "action": action}) != "within_limits":
            raise Stop("policy")
    commit = read_file(directory, "commit.raw")
    tree = read_file(directory, "tree.raw")
    if oid(b"commit", commit) != revision or not commit.startswith(
            b"tree " + oid(b"tree", tree).encode() + b"\n"):
        raise Stop("snapshot")
    digest = hashlib.sha256(b"routine-reader-v1")
    for data in (raw, commit, tree):
        digest.update(hashlib.sha256(data).digest())
    return digest.hexdigest(), commit, tree


def inspect_commit(commit):
    header, separator, _ = commit.partition(b"\n\n")
    require(separator and header.count(b"\ntree ") == 0)
    parents = [line for line in header.split(b"\n") if line.startswith(b"parent ")]
    require(all(re.fullmatch(rb"parent [0-9a-f]{40}", line) for line in parents))
    return {"parents": len(parents)}


def inspect_tree(tree):
    offset = entries = links = submodules = 0
    while offset < len(tree):
        end = tree.index(b"\0", offset)
        mode, name = tree[offset:end].split(b" ", 1)
        require(mode in (b"100644", b"100755", b"40000", b"120000", b"160000"))
        require(name and b"/" not in name and name not in (b".", b".."))
        offset = end + 21  # NUL and one raw SHA-1 object ID
        require(offset <= len(tree))
        entries += 1
        links += mode == b"120000"
        submodules += mode == b"160000"
    return {"entries": entries, "links": links, "submodules": submodules}


def receipt(state):
    return hashlib.sha256(json.dumps(state, sort_keys=True).encode()).hexdigest()


def resume(directory, key, expected):
    state = json.loads(read_file(directory, "state.json").decode(), object_pairs_hook=unique_object)
    fields(state, "id status actions retries elapsed_ns parents receipt")
    saved = state.pop("receipt")
    require(saved == expected == receipt(state))
    require(state["id"] == key and state["status"] == "paused")
    for name in ("actions", "retries", "elapsed_ns", "parents"):
        require(type(state[name]) is int and state[name] >= 0)
    require(state["actions"] == 1 and state["retries"] == 0)
    require(0 < state["elapsed_ns"] < LIMIT_NS)
    return state


def run(args, directory):
    info = os.fstat(directory)
    require(info.st_uid == os.getuid() and stat.S_IMODE(info.st_mode) == 0o700)
    fcntl.flock(directory, fcntl.LOCK_EX | fcntl.LOCK_NB)
    expected = INPUTS | {"state.json"} if args.resume is not None else INPUTS
    found = set()
    with os.scandir(directory) as entries:
        for entry in entries:
            found.add(entry.name)
            if entry.name not in expected:
                raise Stop("state")
    if found != expected or (args.step and args.apply is None):
        raise Stop("state")
    key, commit, tree = snapshot(directory, args.project, args.revision)
    if args.apply is None and args.resume is None:
        return {"id": key, "status": "preview", "actions": 0, "retries": 0}
    if args.apply is not None and args.apply != key:
        raise Stop("approval")

    state = (resume(directory, key, args.resume) if args.resume is not None else
             dict(id=key, actions=0, retries=0, elapsed_ns=0))
    steps = ((inspect_commit, commit), (inspect_tree, tree))
    for inspect, data in steps[state["actions"]:]:
        state.pop("receipt", None)
        state.update(status="pending", actions=state["actions"] + 1)
        save(directory, state)
        remaining = LIMIT_NS - state["elapsed_ns"]
        signal.setitimer(signal.ITIMER_REAL, remaining / LIMIT_NS)
        start = time.monotonic_ns()
        result = inspect(data)
        state["elapsed_ns"] += time.monotonic_ns() - start
        signal.setitimer(signal.ITIMER_REAL, 0)
        if state["elapsed_ns"] >= LIMIT_NS:
            raise Stop("timeout")
        state.update(result, status="complete" if state["actions"] == len(steps) else "paused")
        if state["status"] == "paused":
            state["receipt"] = receipt(state)
        save(directory, state)
        if args.step:
            break
    return state


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("directory", type=Path)
    parser.add_argument("project")
    parser.add_argument("revision")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply")
    mode.add_argument("--resume")
    parser.add_argument("--step", action="store_true")
    args = parser.parse_args()
    signal.signal(signal.SIGALRM, timeout)
    try:
        require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode)
        path = args.directory.resolve(strict=True)
        require(path == args.directory.absolute())
        for parent in (path, *path.parents):
            try:
                (parent / ".git").lstat()
            except FileNotFoundError:
                continue
            raise Stop("checkout")
        directory = os.open(path, os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            report = run(args, directory)
        finally:
            os.close(directory)
    except Stop as error:
        report = {"status": "stopped", "reason": str(error)}
    except BlockingIOError:
        report = {"status": "stopped", "reason": "busy"}
    except (OSError, ValueError, RuntimeError):
        report = {"status": "stopped", "reason": "invalid"}
    print(json.dumps(report))
    return int(report["status"] == "stopped")


if __name__ == "__main__":
    sys.exit(main())
