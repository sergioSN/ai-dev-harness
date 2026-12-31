"""Export the reviewed skill inventory from local Git objects. See docs/skill-catalog.md."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

from harness_profile import ROOT, SKILLS, SOURCES, checked_sha, git, read_files
from routine_policy import fields, require, unique_object
from skill_bundle import RESERVED_NAMES

GUIDANCE = "catalog/guidance.json"
EVALS = "evals/catalog.json"
EXAMPLE = "docs/writing-for-agents.json"
PRODUCER = ("scripts/skill_catalog.py", "scripts/harness_profile.py",
            "scripts/routine_policy.py", "scripts/skill_bundle.py")
MAX_BYTES = 65536
CLIENTS = ("codex", "opencode")
PERMISSIONS = ("read-project", "edit-project", "run-checks", "read-context", "delegate",
               "read-tracker", "write-tracker", "read-history")


def parse(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)


def inventory(revision):
    files = read_files(revision, "skills", "LICENSE", GUIDANCE, EVALS, EXAMPLE, *PRODUCER)
    # Do not accidentally label a modified exporter with the reviewed commit.
    for name in PRODUCER:
        path = ROOT / name
        require(path.resolve() == path and path.is_file())
        require(path.read_bytes().replace(b"\r\n", b"\n") == files[Path(name)])
    require(files[Path("LICENSE")].startswith(b"MIT License\n"))
    expected = {Path("skills", skill, "SKILL.md") for skill in SKILLS}
    require(len(expected) == len(SKILLS))
    require(expected == {path for path in files if path.name == "SKILL.md"})
    for path in expected:
        header = files[path].split(b"---\n", 2)
        require(len(header) == 3 and not header[0])
        require(re.findall(rb"(?m)^name: *(.*)$", header[1]) == [path.parent.name.encode()])
    return (parse(files[Path(p)]) for p in (GUIDANCE, EVALS, EXAMPLE))


def choices(values, allowed):
    require(isinstance(values, list) and values and len(set(values)) == len(values))
    require(set(values).issubset(allowed))


def check_sources(sources, rows, evaluations, example):
    fields(sources, "hallmark impeccable onlyoffice pocock")
    for src in sources.values():
        fields(src, "source revision license clients")
        require(re.fullmatch(r"https://github\.com/[\w-]+/[\w-]+", src["source"], re.ASCII))
        require(int(checked_sha(src["revision"]), 16) != 0)
        require(src["license"] in ("MIT", "Apache-2.0"))
        choices(src["clients"], CLIENTS)
    origins = {src["source"].lower() for src in sources.values()}
    require(len(origins) == len(sources) and origins.isdisjoint(s.lower() for s in SOURCES))

    # Pin changes need review across the existing examples. Validators have no catalog rights.
    fields(evaluations, "apps-embed-sdk apps-plugin-sdk hallmark")
    require(type(example["version"]) is int and example["version"] == 1)
    require(example["name"] == "writing-for-agents")
    pins = [("pocock", example["name"], example)]
    for name, pin in evaluations.items():
        require(pin["scope"] == "project-opt-in")
        pins.append(("hallmark" if name == "hallmark" else "onlyoffice", name, pin))
    for alias, name, pin in pins:
        require(f"{alias}/{name}" in rows)
        for field in ("source", "revision", "license"):
            require(sources[alias][field] == pin[field])


def entry(key, rows, sources):
    alias, skill = key.split("/")
    require(re.fullmatch(r"[a-z][a-z0-9-]{0,62}", skill))
    local = alias == "harness"
    source, row = sources[alias], rows[key]
    labels = "category purpose when avoid example"
    fields(row, labels + " permissions complements" + ("" if local else " path"))
    for label in labels.split():
        value = row[label]
        require(isinstance(value, str) and value.strip() and value.isprintable())
    path = row.get("path", f"skills/{skill}/SKILL.md")
    require(re.fullmatch(r"(?:\.agents/)?skills/(?:[a-z-]+/)?" + skill + r"/SKILL\.md", path))

    clients = {c: "documented" if c in source["clients"] else "unverified" for c in CLIENTS}
    conflicts = sorted(k for k in rows if k != key and k.endswith("/" + skill))
    choices(row["permissions"], PERMISSIONS)
    choices(row["complements"], rows.keys() - {key, *conflicts})
    bundle = "incompatible" if skill in RESERVED_NAMES else "unverified"
    return {**row, "key": key, "id": skill, "path": path, "source": source["source"],
            "revision": source["revision"], "license": source["license"], "clients": clients,
            "scope": "harness" if local else "project-opt-in", "incompatible": conflicts,
            "bundle": "not-applicable" if local else bundle}


def catalog(revision):
    data, evaluations, example = inventory(revision)
    fields(data, "guidanceVersion sources entries")
    require(type(data["guidanceVersion"]) is int and data["guidanceVersion"] == 1)
    sources, rows = data["sources"], data["entries"]
    require(isinstance(rows, dict))
    check_sources(sources, rows, evaluations, example)
    sources["harness"] = dict(source=SOURCES[-1], revision=revision, license="MIT", clients=CLIENTS)
    require({key.split("/")[0] for key in rows} == sources.keys())
    require({key for key in rows if key.startswith("harness/")} ==
            {f"harness/{skill}" for skill in SKILLS})
    entries = [entry(key, rows, sources) for key in sorted(rows)]
    return dict(schemaVersion=1, revision=revision, entries=entries)


def encode(data):
    # Canonicalize both sides so True and 1.0 cannot compare equal to integer 1.
    return json.dumps(data, sort_keys=True, allow_nan=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--revision", action="append", help="require the full reviewed commit at HEAD")
    parser.add_argument("--check", action="store_true", help="verify stdin against --revision")
    args = parser.parse_args()
    try:
        revision = checked_sha(git("rev-parse", "HEAD").decode().strip())
        if args.check or args.revision is not None:
            require(args.revision == [revision])
        expected = catalog(revision)
        output = json.dumps(expected, sort_keys=True, indent=2).encode("ascii") + b"\n"
        require(len(output) <= MAX_BYTES)
        if args.check:
            raw = sys.stdin.buffer.read(MAX_BYTES + 1)
            require(len(raw) <= MAX_BYTES and encode(parse(raw)) == encode(expected))
        else:
            sys.stdout.buffer.write(output)
    except (KeyError, TypeError, ValueError, OSError, RecursionError, subprocess.CalledProcessError):
        print("Catalog rejected. Check the reviewed HEAD, metadata and snapshot.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
