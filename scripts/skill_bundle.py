"""Install one explicitly reviewed text skill offline. See docs/skill-bundle.md."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import sys
from tempfile import TemporaryDirectory

from harness_profile import SKILLS
from routine_policy import fields, require, unique_object

RESERVED_NAMES = (*SKILLS, "hallmark", "impeccable", "retro")


def read(path):
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1)
    require(0 < info.st_size <= 262144 and not info.st_mode & 0o111)
    data = path.read_bytes()
    require(len(data) == info.st_size and "\x00" not in data.decode("utf-8"))
    return data


def directory(path):
    require(path.is_absolute() and path.resolve(strict=True) == path and path.is_dir())


def exact_tree(root, paths):
    directory(root)
    names = {p.split("/")[0] for p in paths}
    require({p.name for p in root.iterdir()} == names)
    for name in names:
        nested = [p.split("/", 1)[1] for p in paths if p.startswith(name + "/")]
        if nested:
            exact_tree(root / name, nested)


def front_matter(raw):
    # A small YAML subset. Never normalize newlines before checking the header.
    header = re.match(rb"---\nname: ([a-z][a-z0-9-]{0,62})\ndescription: "
                      rb"([^\n]{1,4096})\n---\n", raw)
    require(header)
    name, description = (field.decode("utf-8") for field in header.groups())
    require(description[0].isalpha() and not description.endswith(" ") and len(description) <= 1024)
    require(all(c.isalpha() or c in "0123456789 .,()'-" for c in description))
    for field in (name, description):
        require(field.lower() not in ("y", "n", "yes", "no", "on", "off", "true", "false", "null"))
    return name


def check(bundle, name, digest):
    directory(bundle)
    require({p.name for p in bundle.iterdir()} == {"manifest.json", "payload"})
    raw = read(bundle / "manifest.json")
    require(sha256(raw).hexdigest() == digest)
    meta = json.loads(raw.decode(), object_pairs_hook=unique_object)
    fields(meta, "version name mode source revision license files")
    require(type(meta["version"]) is int and meta["version"] == 1)
    require(meta["name"] == name and re.fullmatch("[a-z][a-z0-9-]{0,62}", name))
    require(name not in RESERVED_NAMES)
    require(meta["mode"] in ("original", "alternative"))
    require(meta["license"] in ("MIT", "Apache-2.0", "BSD-3-Clause"))
    require(re.fullmatch(r"https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9_-]+", meta["source"]))
    require(re.fullmatch("[0-9a-f]{40}", meta["revision"]))
    files = meta["files"]
    require(isinstance(files, dict) and 2 <= len(files) <= 16)
    require({"SKILL.md", "LICENSE"} <= files.keys())
    for path in files:
        require(path in ("LICENSE", "agents/openai.yaml") or
                re.fullmatch(r"[A-Z][A-Z0-9-]{0,63}\.md", path))
    root = bundle / "payload"
    exact_tree(root, files)
    data = {p: read(root / p) for p in files}
    for p, content in data.items():
        require(sha256(content).hexdigest() == files[p])
    require(front_matter(data["SKILL.md"]) == name)
    if "agents/openai.yaml" in data:
        require(re.fullmatch(r'interface:\n  display_name: "[\w -]+"\n  short_description: "[\w .,\-]+"\n?',
                             data["agents/openai.yaml"].decode()))
    return meta["mode"], data


def check_scopes(project, dest, name):
    # Fail closed on ambiguous metadata or links in either project catalog.
    for scope in (".agents", ".opencode"):
        skills = project / scope / "skills"
        pending = []
        for folder in (skills.parent, skills):
            try:
                folder.lstat()
            except FileNotFoundError:
                break
            directory(folder)
        else:
            pending.append(skills)
        while pending:
            folder = pending.pop()
            for path in folder.iterdir():
                mode = path.lstat().st_mode
                require(not stat.S_ISLNK(mode))
                if stat.S_ISDIR(mode):
                    directory(path)
                    require(path.name.casefold() != name or path == dest)
                    pending.append(path)
                elif path.name.casefold() == "skill.md":
                    require(path.name == "SKILL.md")
                    declared = front_matter(read(path))
                    require(path.parent == skills / declared)
                    require(declared != name or path.parent == dest)


def install(project, name, data, apply, verify, runtime, checked=False):
    directory(project)
    require(project != Path.home().resolve() and project.parent != project)
    skills = project / (".agents" if runtime == "codex" else ".opencode") / "skills"
    dest = skills / name
    check_scopes(project, dest, name)
    if os.path.lexists(dest):
        exact_tree(dest, data)
        require(all(read(dest / p) == content for p, content in data.items()))
        return "identical"
    require(not verify)
    if not apply:
        return "absent"
    require(checked)
    created = []
    try:
        with TemporaryDirectory(dir=project) as temp:
            stage = Path(temp) / name
            stage.mkdir()
            for p, content in data.items():
                target = stage / p
                target.parent.mkdir(exist_ok=True)
                target.write_bytes(content)
                require(read(target) == content)
            for folder in (skills.parent, skills):
                if not folder.exists():
                    folder.mkdir()
                    created.append(folder)
                directory(folder)
            require(not os.path.lexists(dest))
            stage.rename(dest)
    except BaseException:
        for folder in reversed(created):
            folder.rmdir()
        raise
    return "installed"


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("name")
    parser.add_argument("digest")
    parser.add_argument("--project", type=Path)
    parser.add_argument("--runtime", choices=("codex", "opencode"))
    parser.add_argument("--catalog-checked", action="store_true",
                        help="confirm separate global and native catalog review before writing")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--apply", action="store_true")
    group.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    try:
        mode, data = check(args.bundle, args.name, args.digest)
        require(bool(args.project) == bool(args.runtime))
        require(args.project or not (args.apply or args.verify))
        status = "unchecked"
        if args.project:
            require(args.project != args.bundle and args.project not in args.bundle.parents
                    and args.bundle not in args.project.parents)
            status = install(args.project, args.name, data, args.apply, args.verify, args.runtime, args.catalog_checked)
    except (OSError, ValueError, RuntimeError, TypeError):
        print("Bundle or destination rejected", file=sys.stderr)
        return 2
    print(json.dumps(dict(skill=args.name, mode=mode, runtime=args.runtime, presence=status,
                          discovery="unknown", activation="unknown")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
